from typing import Annotated

from fastapi import Depends

from src.auth.dependencies import CurrentUser, DBSession
from src.profiles.exceptions import ProfileNotFoundError
from src.profiles.models import Profile
from src.profiles.service import get_profile_by_sub


async def valid_profile(
    current_user: CurrentUser,
    session: DBSession,
) -> Profile:
    profile = await get_profile_by_sub(session, current_user.sub)
    if not profile:
        raise ProfileNotFoundError()
    return profile


ValidProfile = Annotated[Profile, Depends(valid_profile)]
