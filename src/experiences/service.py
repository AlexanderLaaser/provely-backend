import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.experiences.models import Experience, Skill
from src.profiles.models import Profile


async def list_experiences(session: AsyncSession, profile: Profile) -> list[Experience]:
    result = await session.execute(
        select(Experience)
        .where(Experience.user_id == profile.id)
        .options(selectinload(Experience.skills))
        .order_by(Experience.created_at.desc())
    )
    return list(result.scalars().all())


async def create_experience(session: AsyncSession, profile: Profile, data: dict) -> Experience:
    skills_data = data.pop("skills", [])
    experience = Experience(id=uuid.uuid4(), user_id=profile.id, **data)
    for skill in skills_data:
        experience.skills.append(Skill(id=uuid.uuid4(), skill_name=skill["skill_name"]))
    session.add(experience)
    await session.commit()
    await session.refresh(experience, ["skills"])
    return experience


async def update_experience(session: AsyncSession, exp: Experience, data: dict) -> Experience:
    skills_data = data.pop("skills", None)
    for key, value in data.items():
        if value is not None:
            setattr(exp, key, value)
    if skills_data is not None:
        for skill in exp.skills:
            await session.delete(skill)
        exp.skills = [Skill(id=uuid.uuid4(), skill_name=s["skill_name"]) for s in skills_data]
    await session.commit()
    await session.refresh(exp, ["skills"])
    return exp


async def delete_experience(session: AsyncSession, exp: Experience) -> None:
    await session.delete(exp)
    await session.commit()
