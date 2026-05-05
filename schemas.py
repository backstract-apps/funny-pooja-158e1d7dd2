from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CareLogs(BaseModel):
    plant_id: int
    task_type: str
    note: Optional[str]=None
    photo_url: Optional[str]=None
    logged_at: str


class ReadCareLogs(BaseModel):
    plant_id: int
    task_type: str
    note: Optional[str]=None
    photo_url: Optional[str]=None
    logged_at: str
    class Config:
        from_attributes = True


class CareTasks(BaseModel):
    plant_id: int
    task_type: str
    frequency_days: int
    next_due_at: Optional[str]=None
    last_completed_at: Optional[str]=None
    is_overdue: int


class ReadCareTasks(BaseModel):
    plant_id: int
    task_type: str
    frequency_days: int
    next_due_at: Optional[str]=None
    last_completed_at: Optional[str]=None
    is_overdue: int
    class Config:
        from_attributes = True


class Plants(BaseModel):
    user_id: int
    species_id: Optional[Union[int, float]]=None
    name: str
    location: Optional[str]=None
    photo_url: Optional[str]=None
    health_status: str
    date_added: Optional[str]=None
    notes: Optional[str]=None
    created_at: Optional[str]=None


class ReadPlants(BaseModel):
    user_id: int
    species_id: Optional[Union[int, float]]=None
    name: str
    location: Optional[str]=None
    photo_url: Optional[str]=None
    health_status: str
    date_added: Optional[str]=None
    notes: Optional[str]=None
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class Species(BaseModel):
    common_name: str
    scientific_name: str
    watering_frequency_days: int
    light_requirement: Optional[str]=None
    difficulty: Optional[str]=None
    is_toxic: int
    description: Optional[str]=None
    thumbnail_url: Optional[str]=None


class ReadSpecies(BaseModel):
    common_name: str
    scientific_name: str
    watering_frequency_days: int
    light_requirement: Optional[str]=None
    difficulty: Optional[str]=None
    is_toxic: int
    description: Optional[str]=None
    thumbnail_url: Optional[str]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at: Optional[str]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at: Optional[str]=None
    class Config:
        from_attributes = True




class PostPlants(BaseModel):
    user_id: Union[int, float] = Field(...)
    species_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    location: Optional[str]=None
    photo_url: Optional[str]=None
    health_status: str = Field(..., max_length=20)
    date_added: Optional[str]=None
    notes: Optional[str]=None
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlantsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    species_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    location: Optional[str]=None
    photo_url: Optional[str]=None
    health_status: str = Field(..., max_length=20)
    date_added: Optional[str]=None
    notes: Optional[str]=None
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostCareLogs(BaseModel):
    plant_id: Union[int, float] = Field(...)
    task_type: str = Field(..., max_length=20)
    note: Optional[str]=None
    photo_url: Optional[str]=None
    logged_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutCareLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    plant_id: Union[int, float] = Field(...)
    task_type: str = Field(..., max_length=20)
    note: Optional[str]=None
    photo_url: Optional[str]=None
    logged_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSpecies(BaseModel):
    common_name: str = Field(..., max_length=100)
    scientific_name: str = Field(..., max_length=150)
    watering_frequency_days: Union[int, float] = Field(...)
    light_requirement: Optional[str]=None
    difficulty: Optional[str]=None
    is_toxic: Union[int, float] = Field(...)
    description: Optional[str]=None
    thumbnail_url: Optional[str]=None

    class Config:
        from_attributes = True



class PutSpeciesId(BaseModel):
    id: str = Field(..., max_length=100)
    common_name: str = Field(..., max_length=100)
    scientific_name: str = Field(..., max_length=150)
    watering_frequency_days: Union[int, float] = Field(...)
    light_requirement: Optional[str]=None
    difficulty: Optional[str]=None
    is_toxic: Union[int, float] = Field(...)
    description: Optional[str]=None
    thumbnail_url: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostCareTasks(BaseModel):
    plant_id: Union[int, float] = Field(...)
    task_type: str = Field(..., max_length=20)
    frequency_days: Union[int, float] = Field(...)
    next_due_at: Optional[str]=None
    last_completed_at: Optional[str]=None
    is_overdue: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutCareTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    plant_id: Union[int, float] = Field(...)
    task_type: str = Field(..., max_length=20)
    frequency_days: Union[int, float] = Field(...)
    next_due_at: Optional[str]=None
    last_completed_at: Optional[str]=None
    is_overdue: Union[int, float] = Field(...)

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

class GetPlantsIdQueryParams(BaseModel):
    """Query parameter validation for get_plants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_plants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCareLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_care_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCareLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_care_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSpeciesIdQueryParams(BaseModel):
    """Query parameter validation for get_species_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSpeciesIdQueryParams(BaseModel):
    """Query parameter validation for delete_species_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCareTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_care_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCareTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_care_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
