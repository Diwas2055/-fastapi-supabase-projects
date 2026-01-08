from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import redis.asyncio as redis
from datetime import datetime
import httpx

from app.database import get_db
from app.config import settings
from app.services.embedding_service import embedding_service
from app.services.chat_service import chat_service

router = APIRouter()


@router.get("/")
async def health_check(db: AsyncSession = Depends(get_db)):
    """Comprehensive health check for AI services."""

    # Check database
    try:
        await db.execute(text("SELECT 1"))
        database_status = "healthy"
    except Exception as e:
        database_status = f"unhealthy: {str(e)}"

    # Check Redis
    try:
        redis_client = redis.from_url(settings.redis_url)
        await redis_client.ping()
        await redis_client.close()
        redis_status = "healthy"
    except Exception as e:
        redis_status = f"unhealthy: {str(e)}"

    # Check Supabase
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.supabase_url}/rest/v1/", timeout=5.0
            )
            supabase_status = (
                "healthy"
                if response.status_code == 200
                else f"unhealthy: {response.status_code}"
            )
    except Exception as e:
        supabase_status = f"unhealthy: {str(e)}"

    # Check Qdrant
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.qdrant_url}/collections", timeout=5.0
            )
            qdrant_status = (
                "healthy"
                if response.status_code == 200
                else f"unhealthy: {response.status_code}"
            )
    except Exception as e:
        qdrant_status = f"unhealthy: {str(e)}"

    # Check AI services
    embedding_status = await embedding_service.health_check()
    chat_status = await chat_service.health_check()

    # Check pgvector extension
    try:
        result = await db.execute(
            text("SELECT extname FROM pg_extension WHERE extname = 'vector'")
        )
        pgvector_installed = result.scalar() is not None
        pgvector_status = "healthy" if pgvector_installed else "not installed"
    except Exception as e:
        pgvector_status = f"unhealthy: {str(e)}"

    # Overall status
    all_services = [
        database_status == "healthy",
        redis_status == "healthy",
        supabase_status == "healthy",
        qdrant_status == "healthy",
        pgvector_status == "healthy",
    ]

    overall_status = "healthy" if all(all_services) else "degraded"

    return {
        "status": overall_status,
        "timestamp": datetime.utcnow(),
        "version": settings.app_version,
        "services": {
            "database": database_status,
            "redis": redis_status,
            "supabase": supabase_status,
            "qdrant": qdrant_status,
            "pgvector": pgvector_status,
        },
        "ai_services": {"embedding": embedding_status, "chat": chat_status},
        "features": {
            "document_processing": True,
            "semantic_search": qdrant_status == "healthy"
            or pgvector_status == "healthy",
            "ai_chat": chat_status.get("openai_available", False)
            or chat_status.get("anthropic_available", False),
            "embeddings": embedding_status.get("openai_available", False)
            or embedding_status.get("local_model_available", False),
        },
    }
