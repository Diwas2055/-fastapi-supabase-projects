from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import redis.asyncio as redis
from datetime import datetime
import httpx

from app.database import get_db
from app.config import settings
from app.schemas.common import HealthCheck

router = APIRouter()


@router.get("/", response_model=HealthCheck)
async def health_check(db: AsyncSession = Depends(get_db)):
    """Health check endpoint."""

    # Check database
    try:
        await db.execute(text("SELECT 1"))
        database_status = "healthy"
    except Exception:
        database_status = "unhealthy"

    # Check Redis
    try:
        redis_client = redis.from_url(settings.redis_url)
        await redis_client.ping()
        await redis_client.close()
        redis_status = "healthy"
    except Exception:
        redis_status = "unhealthy"

    # Check Supabase
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.supabase_url}/rest/v1/", timeout=5.0
            )
            supabase_status = "healthy" if response.status_code == 200 else "unhealthy"
    except Exception:
        supabase_status = "unhealthy"

    # Overall status
    overall_status = (
        "healthy"
        if all(
            [
                database_status == "healthy",
                redis_status == "healthy",
                supabase_status == "healthy",
            ]
        )
        else "unhealthy"
    )

    return HealthCheck(
        status=overall_status,
        timestamp=datetime.utcnow(),
        version=settings.app_version,
        database=database_status,
        redis=redis_status,
        supabase=supabase_status,
    )
