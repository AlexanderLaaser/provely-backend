from fastapi import HTTPException


class ExperienceNotFoundError(HTTPException):
    def __init__(self):
        super().__init__(status_code=404, detail="Experience not found")


class NotExperienceOwnerError(HTTPException):
    def __init__(self):
        super().__init__(status_code=403, detail="Not your experience")
