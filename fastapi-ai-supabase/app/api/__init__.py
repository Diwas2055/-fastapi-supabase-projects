from fastapi import APIRouter
from app.api.routes import health, auth, documents, chat, search, recommendations

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(chat.router, prefix="/chat", tags=["ai-chat"])
api_router.include_router(search.router, prefix="/search", tags=["ai-search"])
api_router.include_router(
    recommendations.router, prefix="/recommendations", tags=["ai-recommendations"]
)
