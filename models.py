from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Beans(Base):
    __tablename__ = "beans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    roaster_id = Column(Integer, nullable=True)
    name = Column(String)
    origin_country = Column(String, nullable=True)
    origin_region = Column(String, nullable=True)
    process_method = Column(String, nullable=True)
    roast_level_score = Column(Integer)
    roast_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    tasting_notes_text = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BrewSessions(Base):
    __tablename__ = "brew_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    bean_id = Column(Integer)
    brewed_at_dt = Column(DateTime, server_default=text_sql("now()"))
    extraction_time_seconds = Column(Integer)
    dose_grams = Column(Float)
    yield_grams = Column(Float)
    grind_size = Column(String, nullable=True)
    water_temp_celsius = Column(Float, nullable=True)
    pre_infusion_seconds = Column(Integer, nullable=True)
    flavor_acidity = Column(Integer, nullable=True)
    flavor_sweetness = Column(Integer, nullable=True)
    flavor_body = Column(Integer, nullable=True)
    flavor_bitterness = Column(Integer, nullable=True)
    flavor_aroma = Column(Integer, nullable=True)
    rating = Column(Integer, nullable=True)
    notes_text = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Roasters(Base):
    __tablename__ = "roasters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    location_city = Column(String, nullable=True)
    location_country = Column(String, nullable=True)
    style_note = Column(String, nullable=True)
    website_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserPreferences(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    default_dose_grams = Column(Float, nullable=True)
    default_ratio = Column(Float, nullable=True)
    preferred_extraction_min_seconds = Column(Integer, nullable=True)
    preferred_extraction_max_seconds = Column(Integer, nullable=True)
    unit_system = Column(String, nullable=True)
    equipment_machine_name = Column(String, nullable=True)
    portafilter_size_mm = Column(Integer, nullable=True)
    animations_enabled = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


