from fastapi import HTTPException


class ProfileNotFoundError(HTTPException):
    def __init__(self):
        super().__init__(status_code=404, detail="Profile not found")
