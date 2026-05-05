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




class CareLogs(Base):
    __tablename__ = "care_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plant_id = Column(Integer)
    task_type = Column(String)
    note = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    logged_at = Column(String)


class CareTasks(Base):
    __tablename__ = "care_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plant_id = Column(Integer)
    task_type = Column(String)
    frequency_days = Column(Integer)
    next_due_at = Column(String, nullable=True)
    last_completed_at = Column(String, nullable=True)
    is_overdue = Column(Integer)


class Plants(Base):
    __tablename__ = "plants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    species_id = Column(Integer, nullable=True)
    name = Column(String)
    location = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    health_status = Column(String)
    date_added = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    created_at = Column(String, nullable=True)


class Species(Base):
    __tablename__ = "species"

    id = Column(Integer, primary_key=True, autoincrement=True)
    common_name = Column(String)
    scientific_name = Column(String)
    watering_frequency_days = Column(Integer)
    light_requirement = Column(String, nullable=True)
    difficulty = Column(String, nullable=True)
    is_toxic = Column(Integer)
    description = Column(String, nullable=True)
    thumbnail_url = Column(String, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at = Column(String, nullable=True)


