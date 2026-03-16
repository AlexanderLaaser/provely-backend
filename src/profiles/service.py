import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.profiles.models import Profile


async def get_profile_by_sub(session: AsyncSession, sub: str) -> Profile | None:
    result = await session.execute(select(Profile).where(Profile.sub == sub))
    return result.scalar_one_or_none()


async def get_or_create_profile(session: AsyncSession, claims: dict) -> Profile:
    sub = claims["sub"]
    profile = await get_profile_by_sub(session, sub)
    if profile:
        return profile

    profile = Profile(
        id=uuid.uuid4(),
        sub=sub,
        email=claims.get("email"),
        firstname=claims.get("given_name"),
        lastname=claims.get("family_name"),
        username=claims.get("preferred_username"),
    )
    session.add(profile)
    await session.commit()
    await session.refresh(profile)
    return profile


async def update_profile(session: AsyncSession, profile: Profile, data: dict) -> Profile:
    for key, value in data.items():
        if value is not None:
            setattr(profile, key, value)
    await session.commit()
    await session.refresh(profile)
    return profile
