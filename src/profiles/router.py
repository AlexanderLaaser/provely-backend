from fastapi import APIRouter

from src.auth.dependencies import DBSession
from src.profiles.dependencies import ValidProfile
from src.profiles.models import Profile
from src.profiles.schemas import ProfileResponse, ProfileUpdate
from src.profiles.service import update_profile

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get("/me", response_model=ProfileResponse)
async def get_my_profile(profile: ValidProfile) -> Profile:
    return profile


@router.put("/me", response_model=ProfileResponse)
async def update_my_profile(
    body: ProfileUpdate,
    profile: ValidProfile,
    session: DBSession,
) -> Profile:
    return await update_profile(session, profile, body.model_dump(exclude_none=True))
