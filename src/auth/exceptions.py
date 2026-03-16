from fastapi import HTTPException


class InvalidTokenError(HTTPException):
    def __init__(self):
        super().__init__(status_code=401, detail="Invalid or expired token")


class TokenExpiredError(HTTPException):
    def __init__(self):
        super().__init__(status_code=401, detail="Token has expired")
