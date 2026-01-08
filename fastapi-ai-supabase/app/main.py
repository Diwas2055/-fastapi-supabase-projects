from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from loguru import logger
import sys
from pathlib import Path

from app.config import settings
from app.database import init_db, close_db
from app.api import api_router


# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level=settings.log_level,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("🤖 Starting FastAPI AI application")
    await init_db()
    logger.info("🗄️ Database initialized")

    # Initialize AI services
    from app.services.embedding_service import embedding_service
    from app.services.chat_service import chat_service

    # Health check for AI services
    embedding_status = await embedding_service.health_check()
    chat_status = await chat_service.health_check()

    logger.info(f"🧠 Embedding service status: {embedding_status}")
    logger.info(f"💬 Chat service status: {chat_status}")

    yield

    # Shutdown
    logger.info("🛑 Shutting down FastAPI AI application")
    await close_db()
    logger.info("✅ Database connections closed")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="FastAPI application with AI integrations and self-hosted Supabase",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if settings.is_production:
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["*"]  # Configure with your actual domains
    )

# Mount static files for uploads
upload_dir = Path(settings.upload_dir)
if not upload_dir.exists():
    upload_dir.mkdir(parents=True, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=str(upload_dir)), name="uploads")


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Global exception: {exc}")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# Include API routes
app.include_router(api_router, prefix="/api/v1")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "features": [
            "🤖 AI-powered document processing",
            "🔍 Semantic search with vector database",
            "💬 Intelligent chat interface",
            "📊 AI-driven recommendations",
            "🖼️ Computer vision capabilities",
        ],
        "docs": "/docs" if settings.debug else "Documentation disabled in production",
        "endpoints": {
            "chat": "/api/v1/chat",
            "search": "/api/v1/search",
            "documents": "/api/v1/documents",
            "health": "/api/v1/health",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
