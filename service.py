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


async def get_plants(
    request: Request,
    db: Session,
):

    query = db.query(models.Plants)

    plants_all = query.all()
    plants_all = (
        [new_data.to_dict() for new_data in plants_all] if plants_all else plants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plants_all": plants_all},
    }
    return res


async def get_plants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Plants)
    query = query.filter(and_(models.Plants.id == id))

    plants_one = query.first()

    plants_one = (
        (plants_one.to_dict() if hasattr(plants_one, "to_dict") else vars(plants_one))
        if plants_one
        else plants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plants_one": plants_one},
    }
    return res


async def post_plants(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlants,
):
    user_id: Union[int, float] = raw_data.user_id
    species_id: Union[int, float] = raw_data.species_id
    name: str = raw_data.name
    location: str = raw_data.location
    photo_url: str = raw_data.photo_url
    health_status: str = raw_data.health_status
    date_added: str = raw_data.date_added
    notes: str = raw_data.notes
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "name": name,
        "notes": notes,
        "user_id": user_id,
        "location": location,
        "photo_url": photo_url,
        "created_at": created_at,
        "date_added": date_added,
        "species_id": species_id,
        "health_status": health_status,
    }
    new_plants = models.Plants(**record_to_be_added)
    db.add(new_plants)
    db.commit()
    db.refresh(new_plants)
    plants_inserted_record = new_plants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plants_inserted_record": plants_inserted_record},
    }
    return res


async def put_plants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlantsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    species_id: Union[int, float] = raw_data.species_id
    name: str = raw_data.name
    location: str = raw_data.location
    photo_url: str = raw_data.photo_url
    health_status: str = raw_data.health_status
    date_added: str = raw_data.date_added
    notes: str = raw_data.notes
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Plants)
    query = query.filter(and_(models.Plants.id == id))
    plants_edited_record = query.first()

    if plants_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "notes": notes,
            "user_id": user_id,
            "location": location,
            "photo_url": photo_url,
            "created_at": created_at,
            "date_added": date_added,
            "species_id": species_id,
            "health_status": health_status,
        }.items():
            setattr(plants_edited_record, key, value)

        db.commit()

        db.refresh(plants_edited_record)

        plants_edited_record = (
            plants_edited_record.to_dict()
            if hasattr(plants_edited_record, "to_dict")
            else vars(plants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plants_edited_record": plants_edited_record},
    }
    return res


async def delete_plants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Plants)
    query = query.filter(and_(models.Plants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        plants_deleted = record_to_delete.to_dict()
    else:
        plants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plants_deleted": plants_deleted},
    }
    return res


async def get_care_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.CareLogs)

    care_logs_all = query.all()
    care_logs_all = (
        [new_data.to_dict() for new_data in care_logs_all]
        if care_logs_all
        else care_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_logs_all": care_logs_all},
    }
    return res


async def get_care_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CareLogs)
    query = query.filter(and_(models.CareLogs.id == id))

    care_logs_one = query.first()

    care_logs_one = (
        (
            care_logs_one.to_dict()
            if hasattr(care_logs_one, "to_dict")
            else vars(care_logs_one)
        )
        if care_logs_one
        else care_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_logs_one": care_logs_one},
    }
    return res


async def post_care_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostCareLogs,
):
    plant_id: Union[int, float] = raw_data.plant_id
    task_type: str = raw_data.task_type
    note: str = raw_data.note
    photo_url: str = raw_data.photo_url
    logged_at: str = convert_to_datetime(raw_data.logged_at)

    record_to_be_added = {
        "note": note,
        "plant_id": plant_id,
        "logged_at": logged_at,
        "photo_url": photo_url,
        "task_type": task_type,
    }
    new_care_logs = models.CareLogs(**record_to_be_added)
    db.add(new_care_logs)
    db.commit()
    db.refresh(new_care_logs)
    care_logs_inserted_record = new_care_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_logs_inserted_record": care_logs_inserted_record},
    }
    return res


async def put_care_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCareLogsId,
):
    id: str = raw_data.id
    plant_id: Union[int, float] = raw_data.plant_id
    task_type: str = raw_data.task_type
    note: str = raw_data.note
    photo_url: str = raw_data.photo_url
    logged_at: str = convert_to_datetime(raw_data.logged_at)

    query = db.query(models.CareLogs)
    query = query.filter(and_(models.CareLogs.id == id))
    care_logs_edited_record = query.first()

    if care_logs_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "plant_id": plant_id,
            "logged_at": logged_at,
            "photo_url": photo_url,
            "task_type": task_type,
        }.items():
            setattr(care_logs_edited_record, key, value)

        db.commit()

        db.refresh(care_logs_edited_record)

        care_logs_edited_record = (
            care_logs_edited_record.to_dict()
            if hasattr(care_logs_edited_record, "to_dict")
            else vars(care_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_logs_edited_record": care_logs_edited_record},
    }
    return res


async def delete_care_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CareLogs)
    query = query.filter(and_(models.CareLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        care_logs_deleted = record_to_delete.to_dict()
    else:
        care_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_logs_deleted": care_logs_deleted},
    }
    return res


async def get_species(
    request: Request,
    db: Session,
):

    query = db.query(models.Species)

    species_all = query.all()
    species_all = (
        [new_data.to_dict() for new_data in species_all] if species_all else species_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_all": species_all},
    }
    return res


async def get_species_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Species)
    query = query.filter(and_(models.Species.id == id))

    species_one = query.first()

    species_one = (
        (
            species_one.to_dict()
            if hasattr(species_one, "to_dict")
            else vars(species_one)
        )
        if species_one
        else species_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_one": species_one},
    }
    return res


async def post_species(
    request: Request,
    db: Session,
    raw_data: schemas.PostSpecies,
):
    common_name: str = raw_data.common_name
    scientific_name: str = raw_data.scientific_name
    watering_frequency_days: Union[int, float] = raw_data.watering_frequency_days
    light_requirement: str = raw_data.light_requirement
    difficulty: str = raw_data.difficulty
    is_toxic: Union[int, float] = raw_data.is_toxic
    description: str = raw_data.description
    thumbnail_url: str = raw_data.thumbnail_url

    record_to_be_added = {
        "is_toxic": is_toxic,
        "difficulty": difficulty,
        "common_name": common_name,
        "description": description,
        "thumbnail_url": thumbnail_url,
        "scientific_name": scientific_name,
        "light_requirement": light_requirement,
        "watering_frequency_days": watering_frequency_days,
    }
    new_species = models.Species(**record_to_be_added)
    db.add(new_species)
    db.commit()
    db.refresh(new_species)
    species_inserted_record = new_species.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_inserted_record": species_inserted_record},
    }
    return res


async def put_species_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSpeciesId,
):
    id: str = raw_data.id
    common_name: str = raw_data.common_name
    scientific_name: str = raw_data.scientific_name
    watering_frequency_days: Union[int, float] = raw_data.watering_frequency_days
    light_requirement: str = raw_data.light_requirement
    difficulty: str = raw_data.difficulty
    is_toxic: Union[int, float] = raw_data.is_toxic
    description: str = raw_data.description
    thumbnail_url: str = raw_data.thumbnail_url

    query = db.query(models.Species)
    query = query.filter(and_(models.Species.id == id))
    species_edited_record = query.first()

    if species_edited_record:
        for key, value in {
            "id": id,
            "is_toxic": is_toxic,
            "difficulty": difficulty,
            "common_name": common_name,
            "description": description,
            "thumbnail_url": thumbnail_url,
            "scientific_name": scientific_name,
            "light_requirement": light_requirement,
            "watering_frequency_days": watering_frequency_days,
        }.items():
            setattr(species_edited_record, key, value)

        db.commit()

        db.refresh(species_edited_record)

        species_edited_record = (
            species_edited_record.to_dict()
            if hasattr(species_edited_record, "to_dict")
            else vars(species_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_edited_record": species_edited_record},
    }
    return res


async def delete_species_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Species)
    query = query.filter(and_(models.Species.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        species_deleted = record_to_delete.to_dict()
    else:
        species_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"species_deleted": species_deleted},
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
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at": created_at,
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


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at": created_at,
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


async def get_care_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.CareTasks)

    care_tasks_all = query.all()
    care_tasks_all = (
        [new_data.to_dict() for new_data in care_tasks_all]
        if care_tasks_all
        else care_tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_tasks_all": care_tasks_all},
    }
    return res


async def get_care_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CareTasks)
    query = query.filter(and_(models.CareTasks.id == id))

    care_tasks_one = query.first()

    care_tasks_one = (
        (
            care_tasks_one.to_dict()
            if hasattr(care_tasks_one, "to_dict")
            else vars(care_tasks_one)
        )
        if care_tasks_one
        else care_tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_tasks_one": care_tasks_one},
    }
    return res


async def post_care_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostCareTasks,
):
    plant_id: Union[int, float] = raw_data.plant_id
    task_type: str = raw_data.task_type
    frequency_days: Union[int, float] = raw_data.frequency_days
    next_due_at: str = convert_to_datetime(raw_data.next_due_at)
    last_completed_at: str = convert_to_datetime(raw_data.last_completed_at)
    is_overdue: Union[int, float] = raw_data.is_overdue

    record_to_be_added = {
        "plant_id": plant_id,
        "task_type": task_type,
        "is_overdue": is_overdue,
        "next_due_at": next_due_at,
        "frequency_days": frequency_days,
        "last_completed_at": last_completed_at,
    }
    new_care_tasks = models.CareTasks(**record_to_be_added)
    db.add(new_care_tasks)
    db.commit()
    db.refresh(new_care_tasks)
    care_tasks_inserted_record = new_care_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_tasks_inserted_record": care_tasks_inserted_record},
    }
    return res


async def put_care_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCareTasksId,
):
    id: str = raw_data.id
    plant_id: Union[int, float] = raw_data.plant_id
    task_type: str = raw_data.task_type
    frequency_days: Union[int, float] = raw_data.frequency_days
    next_due_at: str = convert_to_datetime(raw_data.next_due_at)
    last_completed_at: str = convert_to_datetime(raw_data.last_completed_at)
    is_overdue: Union[int, float] = raw_data.is_overdue

    query = db.query(models.CareTasks)
    query = query.filter(and_(models.CareTasks.id == id))
    care_tasks_edited_record = query.first()

    if care_tasks_edited_record:
        for key, value in {
            "id": id,
            "plant_id": plant_id,
            "task_type": task_type,
            "is_overdue": is_overdue,
            "next_due_at": next_due_at,
            "frequency_days": frequency_days,
            "last_completed_at": last_completed_at,
        }.items():
            setattr(care_tasks_edited_record, key, value)

        db.commit()

        db.refresh(care_tasks_edited_record)

        care_tasks_edited_record = (
            care_tasks_edited_record.to_dict()
            if hasattr(care_tasks_edited_record, "to_dict")
            else vars(care_tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_tasks_edited_record": care_tasks_edited_record},
    }
    return res


async def delete_care_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CareTasks)
    query = query.filter(and_(models.CareTasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        care_tasks_deleted = record_to_delete.to_dict()
    else:
        care_tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"care_tasks_deleted": care_tasks_deleted},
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

    secret_key = """Bl3mhDSMDAQ8-iOV0ox8RARxCMQSIg0LsAskboOmhmE="""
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

    secret_key = """Bl3mhDSMDAQ8-iOV0ox8RARxCMQSIg0LsAskboOmhmE="""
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW00Mzg2ODdAeW9wbWFpbC5jb20iLCAidXNlcl9pZCI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEzIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc3ODU4MDI5MSwgImV4cGlyeV90aW1lIjogMTc3ODU4MDI5MX0poTjH0txnTw3sPSXQucM30vR56doN2HqAxPNxpqdCc9lCBqnjsvkQVtz1aIeTu95ucsKMdS5KEWdcvOxipvIM",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_3642347ad22c4a5bb6f1732481e5edc3",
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
            """Bl3mhDSMDAQ8-iOV0ox8RARxCMQSIg0LsAskboOmhmE=""",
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
