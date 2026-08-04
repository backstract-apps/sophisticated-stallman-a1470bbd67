from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Beans(BaseModel):
    user_id: int
    roaster_id: Optional[Union[int, float]]=None
    name: str
    origin_country: Optional[str]=None
    origin_region: Optional[str]=None
    process_method: Optional[str]=None
    roast_level_score: int
    roast_date_dt: Optional[Any]=None
    tasting_notes_text: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBeans(BaseModel):
    user_id: int
    roaster_id: Optional[Union[int, float]]=None
    name: str
    origin_country: Optional[str]=None
    origin_region: Optional[str]=None
    process_method: Optional[str]=None
    roast_level_score: int
    roast_date_dt: Optional[Any]=None
    tasting_notes_text: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BrewSessions(BaseModel):
    user_id: int
    bean_id: int
    brewed_at_dt: Any
    extraction_time_seconds: int
    dose_grams: float
    yield_grams: float
    grind_size: Optional[str]=None
    water_temp_celsius: Optional[float]=None
    pre_infusion_seconds: Optional[Union[int, float]]=None
    flavor_acidity: Optional[Union[int, float]]=None
    flavor_sweetness: Optional[Union[int, float]]=None
    flavor_body: Optional[Union[int, float]]=None
    flavor_bitterness: Optional[Union[int, float]]=None
    flavor_aroma: Optional[Union[int, float]]=None
    rating: Optional[Union[int, float]]=None
    notes_text: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBrewSessions(BaseModel):
    user_id: int
    bean_id: int
    brewed_at_dt: Any
    extraction_time_seconds: int
    dose_grams: float
    yield_grams: float
    grind_size: Optional[str]=None
    water_temp_celsius: Optional[float]=None
    pre_infusion_seconds: Optional[Union[int, float]]=None
    flavor_acidity: Optional[Union[int, float]]=None
    flavor_sweetness: Optional[Union[int, float]]=None
    flavor_body: Optional[Union[int, float]]=None
    flavor_bitterness: Optional[Union[int, float]]=None
    flavor_aroma: Optional[Union[int, float]]=None
    rating: Optional[Union[int, float]]=None
    notes_text: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Roasters(BaseModel):
    name: str
    location_city: Optional[str]=None
    location_country: Optional[str]=None
    style_note: Optional[str]=None
    website_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRoasters(BaseModel):
    name: str
    location_city: Optional[str]=None
    location_country: Optional[str]=None
    style_note: Optional[str]=None
    website_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserPreferences(BaseModel):
    user_id: int
    default_dose_grams: Optional[float]=None
    default_ratio: Optional[float]=None
    preferred_extraction_min_seconds: Optional[Union[int, float]]=None
    preferred_extraction_max_seconds: Optional[Union[int, float]]=None
    unit_system: Optional[str]=None
    equipment_machine_name: Optional[str]=None
    portafilter_size_mm: Optional[Union[int, float]]=None
    animations_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserPreferences(BaseModel):
    user_id: int
    default_dose_grams: Optional[float]=None
    default_ratio: Optional[float]=None
    preferred_extraction_min_seconds: Optional[Union[int, float]]=None
    preferred_extraction_max_seconds: Optional[Union[int, float]]=None
    unit_system: Optional[str]=None
    equipment_machine_name: Optional[str]=None
    portafilter_size_mm: Optional[Union[int, float]]=None
    animations_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostBrewSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    bean_id: Union[int, float] = Field(...)
    brewed_at_dt: str = Field(..., max_length=100)
    extraction_time_seconds: Union[int, float] = Field(...)
    dose_grams: Any = Field(...)
    yield_grams: Any = Field(...)
    grind_size: Optional[str]=None
    water_temp_celsius: Optional[Any]=None
    pre_infusion_seconds: Optional[Union[int, float]]=None
    flavor_acidity: Optional[Union[int, float]]=None
    flavor_sweetness: Optional[Union[int, float]]=None
    flavor_body: Optional[Union[int, float]]=None
    flavor_bitterness: Optional[Union[int, float]]=None
    flavor_aroma: Optional[Union[int, float]]=None
    rating: Optional[Union[int, float]]=None
    notes_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserPreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    default_dose_grams: Optional[Any]=None
    default_ratio: Optional[Any]=None
    preferred_extraction_min_seconds: Optional[Union[int, float]]=None
    preferred_extraction_max_seconds: Optional[Union[int, float]]=None
    unit_system: Optional[str]=None
    equipment_machine_name: Optional[str]=None
    portafilter_size_mm: Optional[Union[int, float]]=None
    animations_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    default_dose_grams: Optional[Any]=None
    default_ratio: Optional[Any]=None
    preferred_extraction_min_seconds: Optional[Union[int, float]]=None
    preferred_extraction_max_seconds: Optional[Union[int, float]]=None
    unit_system: Optional[str]=None
    equipment_machine_name: Optional[str]=None
    portafilter_size_mm: Optional[Union[int, float]]=None
    animations_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBrewSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    bean_id: Union[int, float] = Field(...)
    brewed_at_dt: str = Field(..., max_length=100)
    extraction_time_seconds: Union[int, float] = Field(...)
    dose_grams: Any = Field(...)
    yield_grams: Any = Field(...)
    grind_size: Optional[str]=None
    water_temp_celsius: Optional[Any]=None
    pre_infusion_seconds: Optional[Union[int, float]]=None
    flavor_acidity: Optional[Union[int, float]]=None
    flavor_sweetness: Optional[Union[int, float]]=None
    flavor_body: Optional[Union[int, float]]=None
    flavor_bitterness: Optional[Union[int, float]]=None
    flavor_aroma: Optional[Union[int, float]]=None
    rating: Optional[Union[int, float]]=None
    notes_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRoasters(BaseModel):
    name: str = Field(..., max_length=255)
    location_city: Optional[str]=None
    location_country: Optional[str]=None
    style_note: Optional[str]=None
    website_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoastersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    location_city: Optional[str]=None
    location_country: Optional[str]=None
    style_note: Optional[str]=None
    website_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBeans(BaseModel):
    user_id: Union[int, float] = Field(...)
    roaster_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    origin_country: Optional[str]=None
    origin_region: Optional[str]=None
    process_method: Optional[str]=None
    roast_level_score: Union[int, float] = Field(...)
    roast_date_dt: Optional[str]=None
    tasting_notes_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBeansId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    roaster_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    origin_country: Optional[str]=None
    origin_region: Optional[str]=None
    process_method: Optional[str]=None
    roast_level_score: Union[int, float] = Field(...)
    roast_date_dt: Optional[str]=None
    tasting_notes_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetBrewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_brew_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBeansIdQueryParams(BaseModel):
    """Query parameter validation for get_beans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBrewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_brew_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoastersIdQueryParams(BaseModel):
    """Query parameter validation for get_roasters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBeansIdQueryParams(BaseModel):
    """Query parameter validation for delete_beans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoastersIdQueryParams(BaseModel):
    """Query parameter validation for delete_roasters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
