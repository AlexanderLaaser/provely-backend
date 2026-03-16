from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text

from src.auth.dependencies import DBSession

HealthResponse = dict | JSONResponse

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
async def liveness() -> dict:
    return {"status": "ok"}


@router.get("/ready", response_model=None)
async def readiness(session: DBSession) -> HealthResponse:
    try:
        await session.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return {"status": "ready"}
