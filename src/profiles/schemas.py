import uuid
from datetime import datetime

from pydantic import BaseModel


class ProfileResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    sub: str
    email: str | None
    username: str | None
    firstname: str | None
    lastname: str | None
    headline: str | None
    created_at: datetime
    updated_at: datetime


class ProfileUpdate(BaseModel):
    username: str | None = None
    firstname: str | None = None
    lastname: str | None = None
    headline: str | None = None
