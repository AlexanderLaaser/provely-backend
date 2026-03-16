from pydantic import BaseModel


class UserClaims(BaseModel):
    sub: str
    email: str | None = None
    name: str | None = None
    given_name: str | None = None
    family_name: str | None = None
