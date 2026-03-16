from typing import Annotated

import httpx
from cachetools import TTLCache
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.constants import ALGORITHM, JWKS_TTL_SECONDS
from src.auth.exceptions import InvalidTokenError
from src.auth.schemas import UserClaims
from src.config import settings
from src.database import get_session
from src.profiles.service import get_or_create_profile

_jwks_cache: TTLCache = TTLCache(maxsize=1, ttl=JWKS_TTL_SECONDS)
_CACHE_KEY = "jwks"

# function to fetch keycloaks public keys when decrypting the JWT token, and to validate the token and extract user claims
async def _get_jwks() -> dict:
    if _CACHE_KEY in _jwks_cache:
        return _jwks_cache[_CACHE_KEY]
    async with httpx.AsyncClient() as client:
        response = await client.get(settings.OIDC_JWKS_URI, timeout=10)
    response.raise_for_status()
    keys = response.json()
    _jwks_cache[_CACHE_KEY] = keys
    return keys

# function to validate the JWT token and extract user claims
async def _validate_jwt(token: str) -> dict:
    try:
        keys = await _get_jwks()
        return jwt.decode(
            token,
            keys,
            algorithms=[ALGORITHM],
            audience=settings.OIDC_AUDIENCE,
            issuer=settings.OIDC_ISSUER,
            options={"verify_exp": True},
        )
    except JWTError:
        raise InvalidTokenError()

# Dependency to get the current user from the JWT token, and to create a profile if it doesn't exist
async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserClaims:
    payload = await _validate_jwt(credentials.credentials)
    await get_or_create_profile(session, payload)
    return UserClaims(
        sub=payload["sub"],
        email=payload.get("email"),
        name=payload.get("name"),
        given_name=payload.get("given_name"),
        family_name=payload.get("family_name"),
    )


# Reusable type aliases
DBSession = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[UserClaims, Depends(get_current_user)]
