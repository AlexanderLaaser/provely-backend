from fastapi import APIRouter, Request

from src.auth.dependencies import DBSession
from src.experiences.dependencies import ValidOwnedExperience
from src.experiences.models import Experience
from src.experiences.schemas import (
    ExperienceCreate,
    ExperienceResponse,
    ExperienceUpdate,
)
from src.experiences.service import (
    create_experience,
    delete_experience,
    list_experiences,
    update_experience,
)
from src.limiter import limiter
from src.profiles.dependencies import ValidProfile

router = APIRouter(prefix="/experiences", tags=["experiences"])


@router.get("", response_model=list[ExperienceResponse])
async def get_experiences(
    profile: ValidProfile,
    session: DBSession,
) -> list[Experience]:
    return await list_experiences(session, profile)


@router.post("", response_model=ExperienceResponse, status_code=201)
@limiter.limit("20/minute")
async def create_new_experience(
    request: Request,
    body: ExperienceCreate,
    profile: ValidProfile,
    session: DBSession,
) -> Experience:
    return await create_experience(session, profile, body.model_dump())


@router.put("/{experience_id}", response_model=ExperienceResponse)
async def update_existing_experience(
    body: ExperienceUpdate,
    exp: ValidOwnedExperience,
    session: DBSession,
) -> Experience:
    return await update_experience(session, exp, body.model_dump(exclude_none=True))


@router.delete("/{experience_id}", status_code=204)
async def delete_existing_experience(
    exp: ValidOwnedExperience,
    session: DBSession,
) -> None:
    await delete_experience(session, exp)
