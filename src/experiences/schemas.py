import uuid
from datetime import date, datetime

from pydantic import BaseModel


class SkillResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    skill_name: str
    proficiency: int


class SkillCreate(BaseModel):
    skill_name: str


class ExperienceResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    company: str
    location: str | None
    description: str | None
    start_date: date | None
    end_date: date | None
    is_current: bool
    created_at: datetime
    updated_at: datetime
    skills: list[SkillResponse] = []


class ExperienceCreate(BaseModel):
    title: str
    company: str
    location: str | None = None
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    is_current: bool = False
    skills: list[SkillCreate] = []


class ExperienceUpdate(BaseModel):
    title: str | None = None
    company: str | None = None
    location: str | None = None
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    is_current: bool | None = None
    skills: list[SkillCreate] | None = None
