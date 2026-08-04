from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_brew_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.BrewSessions)

    brew_sessions_all = query.all()
    brew_sessions_all = (
        [new_data.to_dict() for new_data in brew_sessions_all]
        if brew_sessions_all
        else brew_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brew_sessions_all": brew_sessions_all},
    }
    return res


async def get_brew_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrewSessions)
    query = query.filter(and_(models.BrewSessions.id == id))

    brew_sessions_one = query.first()

    brew_sessions_one = (
        (
            brew_sessions_one.to_dict()
            if hasattr(brew_sessions_one, "to_dict")
            else vars(brew_sessions_one)
        )
        if brew_sessions_one
        else brew_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brew_sessions_one": brew_sessions_one},
    }
    return res


async def post_brew_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostBrewSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    bean_id: Union[int, float] = raw_data.bean_id
    brewed_at_dt: str = convert_to_datetime(raw_data.brewed_at_dt)
    extraction_time_seconds: Union[int, float] = raw_data.extraction_time_seconds
    dose_grams: float = raw_data.dose_grams
    yield_grams: float = raw_data.yield_grams
    grind_size: str = raw_data.grind_size
    water_temp_celsius: float = raw_data.water_temp_celsius
    pre_infusion_seconds: Union[int, float] = raw_data.pre_infusion_seconds
    flavor_acidity: Union[int, float] = raw_data.flavor_acidity
    flavor_sweetness: Union[int, float] = raw_data.flavor_sweetness
    flavor_body: Union[int, float] = raw_data.flavor_body
    flavor_bitterness: Union[int, float] = raw_data.flavor_bitterness
    flavor_aroma: Union[int, float] = raw_data.flavor_aroma
    rating: Union[int, float] = raw_data.rating
    notes_text: str = raw_data.notes_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "bean_id": bean_id,
        "user_id": user_id,
        "dose_grams": dose_grams,
        "grind_size": grind_size,
        "notes_text": notes_text,
        "flavor_body": flavor_body,
        "yield_grams": yield_grams,
        "brewed_at_dt": brewed_at_dt,
        "flavor_aroma": flavor_aroma,
        "created_at_dt": created_at_dt,
        "flavor_acidity": flavor_acidity,
        "flavor_sweetness": flavor_sweetness,
        "flavor_bitterness": flavor_bitterness,
        "water_temp_celsius": water_temp_celsius,
        "pre_infusion_seconds": pre_infusion_seconds,
        "extraction_time_seconds": extraction_time_seconds,
    }
    new_brew_sessions = models.BrewSessions(**record_to_be_added)
    db.add(new_brew_sessions)
    db.commit()
    db.refresh(new_brew_sessions)
    brew_sessions_inserted_record = new_brew_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brew_sessions_inserted_record": brew_sessions_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_roasters(
    request: Request,
    db: Session,
):

    query = db.query(models.Roasters)

    roasters_all = query.all()
    roasters_all = (
        [new_data.to_dict() for new_data in roasters_all]
        if roasters_all
        else roasters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roasters_all": roasters_all},
    }
    return res


async def get_beans(
    request: Request,
    db: Session,
):

    query = db.query(models.Beans)

    beans_all = query.all()
    beans_all = (
        [new_data.to_dict() for new_data in beans_all] if beans_all else beans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beans_all": beans_all},
    }
    return res


async def get_beans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Beans)
    query = query.filter(and_(models.Beans.id == id))

    beans_one = query.first()

    beans_one = (
        (beans_one.to_dict() if hasattr(beans_one, "to_dict") else vars(beans_one))
        if beans_one
        else beans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beans_one": beans_one},
    }
    return res


async def get_user_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPreferences)

    user_preferences_all = query.all()
    user_preferences_all = (
        [new_data.to_dict() for new_data in user_preferences_all]
        if user_preferences_all
        else user_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_all": user_preferences_all},
    }
    return res


async def get_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    user_preferences_one = query.first()

    user_preferences_one = (
        (
            user_preferences_one.to_dict()
            if hasattr(user_preferences_one, "to_dict")
            else vars(user_preferences_one)
        )
        if user_preferences_one
        else user_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_one": user_preferences_one},
    }
    return res


async def post_user_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    default_dose_grams: float = raw_data.default_dose_grams
    default_ratio: float = raw_data.default_ratio
    preferred_extraction_min_seconds: Union[int, float] = (
        raw_data.preferred_extraction_min_seconds
    )
    preferred_extraction_max_seconds: Union[int, float] = (
        raw_data.preferred_extraction_max_seconds
    )
    unit_system: str = raw_data.unit_system
    equipment_machine_name: str = raw_data.equipment_machine_name
    portafilter_size_mm: Union[int, float] = raw_data.portafilter_size_mm
    animations_enabled: Union[int, float] = raw_data.animations_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "unit_system": unit_system,
        "created_at_dt": created_at_dt,
        "default_ratio": default_ratio,
        "updated_at_dt": updated_at_dt,
        "animations_enabled": animations_enabled,
        "default_dose_grams": default_dose_grams,
        "portafilter_size_mm": portafilter_size_mm,
        "equipment_machine_name": equipment_machine_name,
        "preferred_extraction_max_seconds": preferred_extraction_max_seconds,
        "preferred_extraction_min_seconds": preferred_extraction_min_seconds,
    }
    new_user_preferences = models.UserPreferences(**record_to_be_added)
    db.add(new_user_preferences)
    db.commit()
    db.refresh(new_user_preferences)
    user_preferences_inserted_record = new_user_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_inserted_record": user_preferences_inserted_record},
    }
    return res


async def put_user_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    default_dose_grams: float = raw_data.default_dose_grams
    default_ratio: float = raw_data.default_ratio
    preferred_extraction_min_seconds: Union[int, float] = (
        raw_data.preferred_extraction_min_seconds
    )
    preferred_extraction_max_seconds: Union[int, float] = (
        raw_data.preferred_extraction_max_seconds
    )
    unit_system: str = raw_data.unit_system
    equipment_machine_name: str = raw_data.equipment_machine_name
    portafilter_size_mm: Union[int, float] = raw_data.portafilter_size_mm
    animations_enabled: Union[int, float] = raw_data.animations_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))
    user_preferences_edited_record = query.first()

    if user_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "unit_system": unit_system,
            "created_at_dt": created_at_dt,
            "default_ratio": default_ratio,
            "updated_at_dt": updated_at_dt,
            "animations_enabled": animations_enabled,
            "default_dose_grams": default_dose_grams,
            "portafilter_size_mm": portafilter_size_mm,
            "equipment_machine_name": equipment_machine_name,
            "preferred_extraction_max_seconds": preferred_extraction_max_seconds,
            "preferred_extraction_min_seconds": preferred_extraction_min_seconds,
        }.items():
            setattr(user_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_preferences_edited_record)

        user_preferences_edited_record = (
            user_preferences_edited_record.to_dict()
            if hasattr(user_preferences_edited_record, "to_dict")
            else vars(user_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_edited_record": user_preferences_edited_record},
    }
    return res


async def put_brew_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBrewSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    bean_id: Union[int, float] = raw_data.bean_id
    brewed_at_dt: str = convert_to_datetime(raw_data.brewed_at_dt)
    extraction_time_seconds: Union[int, float] = raw_data.extraction_time_seconds
    dose_grams: float = raw_data.dose_grams
    yield_grams: float = raw_data.yield_grams
    grind_size: str = raw_data.grind_size
    water_temp_celsius: float = raw_data.water_temp_celsius
    pre_infusion_seconds: Union[int, float] = raw_data.pre_infusion_seconds
    flavor_acidity: Union[int, float] = raw_data.flavor_acidity
    flavor_sweetness: Union[int, float] = raw_data.flavor_sweetness
    flavor_body: Union[int, float] = raw_data.flavor_body
    flavor_bitterness: Union[int, float] = raw_data.flavor_bitterness
    flavor_aroma: Union[int, float] = raw_data.flavor_aroma
    rating: Union[int, float] = raw_data.rating
    notes_text: str = raw_data.notes_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BrewSessions)
    query = query.filter(and_(models.BrewSessions.id == id))
    brew_sessions_edited_record = query.first()

    if brew_sessions_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "bean_id": bean_id,
            "user_id": user_id,
            "dose_grams": dose_grams,
            "grind_size": grind_size,
            "notes_text": notes_text,
            "flavor_body": flavor_body,
            "yield_grams": yield_grams,
            "brewed_at_dt": brewed_at_dt,
            "flavor_aroma": flavor_aroma,
            "created_at_dt": created_at_dt,
            "flavor_acidity": flavor_acidity,
            "flavor_sweetness": flavor_sweetness,
            "flavor_bitterness": flavor_bitterness,
            "water_temp_celsius": water_temp_celsius,
            "pre_infusion_seconds": pre_infusion_seconds,
            "extraction_time_seconds": extraction_time_seconds,
        }.items():
            setattr(brew_sessions_edited_record, key, value)

        db.commit()

        db.refresh(brew_sessions_edited_record)

        brew_sessions_edited_record = (
            brew_sessions_edited_record.to_dict()
            if hasattr(brew_sessions_edited_record, "to_dict")
            else vars(brew_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brew_sessions_edited_record": brew_sessions_edited_record},
    }
    return res


async def delete_brew_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrewSessions)
    query = query.filter(and_(models.BrewSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        brew_sessions_deleted = record_to_delete.to_dict()
    else:
        brew_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brew_sessions_deleted": brew_sessions_deleted},
    }
    return res


async def get_roasters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Roasters)
    query = query.filter(and_(models.Roasters.id == id))

    roasters_one = query.first()

    roasters_one = (
        (
            roasters_one.to_dict()
            if hasattr(roasters_one, "to_dict")
            else vars(roasters_one)
        )
        if roasters_one
        else roasters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roasters_one": roasters_one},
    }
    return res


async def post_roasters(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoasters,
):
    name: str = raw_data.name
    location_city: str = raw_data.location_city
    location_country: str = raw_data.location_country
    style_note: str = raw_data.style_note
    website_url: str = raw_data.website_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "style_note": style_note,
        "website_url": website_url,
        "created_at_dt": created_at_dt,
        "location_city": location_city,
        "location_country": location_country,
    }
    new_roasters = models.Roasters(**record_to_be_added)
    db.add(new_roasters)
    db.commit()
    db.refresh(new_roasters)
    roasters_inserted_record = new_roasters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roasters_inserted_record": roasters_inserted_record},
    }
    return res


async def put_roasters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoastersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    location_city: str = raw_data.location_city
    location_country: str = raw_data.location_country
    style_note: str = raw_data.style_note
    website_url: str = raw_data.website_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Roasters)
    query = query.filter(and_(models.Roasters.id == id))
    roasters_edited_record = query.first()

    if roasters_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "style_note": style_note,
            "website_url": website_url,
            "created_at_dt": created_at_dt,
            "location_city": location_city,
            "location_country": location_country,
        }.items():
            setattr(roasters_edited_record, key, value)

        db.commit()

        db.refresh(roasters_edited_record)

        roasters_edited_record = (
            roasters_edited_record.to_dict()
            if hasattr(roasters_edited_record, "to_dict")
            else vars(roasters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roasters_edited_record": roasters_edited_record},
    }
    return res


async def post_beans(
    request: Request,
    db: Session,
    raw_data: schemas.PostBeans,
):
    user_id: Union[int, float] = raw_data.user_id
    roaster_id: Union[int, float] = raw_data.roaster_id
    name: str = raw_data.name
    origin_country: str = raw_data.origin_country
    origin_region: str = raw_data.origin_region
    process_method: str = raw_data.process_method
    roast_level_score: Union[int, float] = raw_data.roast_level_score
    roast_date_dt: str = convert_to_datetime(raw_data.roast_date_dt)
    tasting_notes_text: str = raw_data.tasting_notes_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "roaster_id": roaster_id,
        "created_at_dt": created_at_dt,
        "origin_region": origin_region,
        "roast_date_dt": roast_date_dt,
        "origin_country": origin_country,
        "process_method": process_method,
        "roast_level_score": roast_level_score,
        "tasting_notes_text": tasting_notes_text,
    }
    new_beans = models.Beans(**record_to_be_added)
    db.add(new_beans)
    db.commit()
    db.refresh(new_beans)
    beans_inserted_record = new_beans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beans_inserted_record": beans_inserted_record},
    }
    return res


async def put_beans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBeansId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    roaster_id: Union[int, float] = raw_data.roaster_id
    name: str = raw_data.name
    origin_country: str = raw_data.origin_country
    origin_region: str = raw_data.origin_region
    process_method: str = raw_data.process_method
    roast_level_score: Union[int, float] = raw_data.roast_level_score
    roast_date_dt: str = convert_to_datetime(raw_data.roast_date_dt)
    tasting_notes_text: str = raw_data.tasting_notes_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Beans)
    query = query.filter(and_(models.Beans.id == id))
    beans_edited_record = query.first()

    if beans_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "roaster_id": roaster_id,
            "created_at_dt": created_at_dt,
            "origin_region": origin_region,
            "roast_date_dt": roast_date_dt,
            "origin_country": origin_country,
            "process_method": process_method,
            "roast_level_score": roast_level_score,
            "tasting_notes_text": tasting_notes_text,
        }.items():
            setattr(beans_edited_record, key, value)

        db.commit()

        db.refresh(beans_edited_record)

        beans_edited_record = (
            beans_edited_record.to_dict()
            if hasattr(beans_edited_record, "to_dict")
            else vars(beans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beans_edited_record": beans_edited_record},
    }
    return res


async def delete_beans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Beans)
    query = query.filter(and_(models.Beans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        beans_deleted = record_to_delete.to_dict()
    else:
        beans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"beans_deleted": beans_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """IhNMcctBAGhaaDHqkbw9chAwnPmHR-t6F4isw_GnKM0=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def delete_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_preferences_deleted = record_to_delete.to_dict()
    else:
        user_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_deleted": user_preferences_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """IhNMcctBAGhaaDHqkbw9chAwnPmHR-t6F4isw_GnKM0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_roasters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Roasters)
    query = query.filter(and_(models.Roasters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        roasters_deleted = record_to_delete.to_dict()
    else:
        roasters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roasters_deleted": roasters_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """IhNMcctBAGhaaDHqkbw9chAwnPmHR-t6F4isw_GnKM0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpK2ZyZWVwbGFuQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICIwODNkMjVlZTE4YTY0ODgwYjA3YWU4MTUzNDczZTk5ZSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEyIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICIwODNkMjVlZTE4YTY0ODgwYjA3YWU4MTUzNDczZTk5ZSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NTUxNzg3MCwgImV4cGlyeV90aW1lIjogMTc4NTUxNzg3MH2pAEvzNi8L2sktSoHuE48eUpYFuWgQRsbxSra-iRMzS0705zIxMREC4Y4iYCFp0O7_TM9812sgTXM4egCOMs0E",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_bb999db83401410d985027f5cd5d0ee3",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
