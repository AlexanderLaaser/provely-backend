import uuid
from typing import Annotated

from fastapi import Depends

from src.auth.dependencies import DBSession
from src.experiences.exceptions import ExperienceNotFoundError, NotExperienceOwnerError
from src.experiences.models import Experience
from src.profiles.dependencies import ValidProfile


async def valid_experience_id(
    experience_id: uuid.UUID,
    session: DBSession,
) -> Experience:
    exp = await session.get(Experience, experience_id)
    if not exp:
        raise ExperienceNotFoundError()
    return exp


async def valid_owned_experience(
    exp: Annotated[Experience, Depends(valid_experience_id)],
    profile: ValidProfile,
) -> Experience:
    if exp.user_id != profile.id:
        raise NotExperienceOwnerError()
    return exp


ValidOwnedExperience = Annotated[Experience, Depends(valid_owned_experience)]
