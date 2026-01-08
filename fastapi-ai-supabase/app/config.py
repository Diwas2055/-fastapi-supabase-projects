from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Supabase
    supabase_url: str = Field(..., description="Supabase project URL")
    supabase_anon_key: str = Field(..., description="Supabase anonymous key")
    supabase_service_role_key: str = Field(..., description="Supabase service role key")
    supabase_jwt_secret: str = Field(..., description="Supabase JWT secret")

    # Database
    database_url: str = Field(..., description="Database connection URL")
    database_pool_size: int = Field(
        default=20, description="Database connection pool size"
    )
    database_max_overflow: int = Field(
        default=30, description="Database max overflow connections"
    )

    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379/1", description="Redis connection URL"
    )

    # Vector Database
    qdrant_url: str = Field(
        default="http://localhost:6333", description="Qdrant connection URL"
    )
    qdrant_api_key: str = Field(default="", description="Qdrant API key")
    vector_dimension: int = Field(
        default=1536, description="Vector embedding dimension"
    )

    # AI Services
    openai_api_key: str = Field(default="", description="OpenAI API key")
    anthropic_api_key: str = Field(default="", description="Anthropic API key")
    huggingface_api_key: str = Field(default="", description="Hugging Face API key")

    # AI Model Configuration
    embedding_model: str = Field(
        default="text-embedding-ada-002", description="Default embedding model"
    )
    chat_model: str = Field(default="gpt-3.5-turbo", description="Default chat model")
    vision_model: str = Field(
        default="gpt-4-vision-preview", description="Default vision model"
    )
    local_embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Local embedding model",
    )

    # Application
    app_name: str = Field(
        default="FastAPI AI Supabase App", description="Application name"
    )
    app_version: str = Field(default="1.0.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    secret_key: str = Field(..., description="Secret key for JWT")
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(
        default=30, description="Access token expiration"
    )
    refresh_token_expire_days: int = Field(
        default=7, description="Refresh token expiration"
    )

    # Encryption
    encryption_key: str = Field(..., description="Encryption key for sensitive data")

    # Webhook
    webhook_secret: str = Field(..., description="Webhook verification secret")

    # Environment
    environment: str = Field(default="development", description="Environment")

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")

    # CORS
    allowed_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8001"],
        description="Allowed CORS origins",
    )

    # Rate Limiting
    rate_limit_per_minute: int = Field(default=100, description="Rate limit per minute")

    # File Upload
    max_file_size: int = Field(
        default=10485760, description="Maximum file size in bytes (10MB)"
    )
    upload_dir: str = Field(default="uploads", description="Upload directory")
    allowed_file_types: List[str] = Field(
        default=["pdf", "docx", "txt", "md", "jpg", "jpeg", "png", "gif"],
        description="Allowed file types",
    )

    # AI Processing
    max_tokens: int = Field(default=4000, description="Maximum tokens for AI responses")
    temperature: float = Field(default=0.7, description="AI model temperature")
    chunk_size: int = Field(default=1000, description="Document chunk size")
    chunk_overlap: int = Field(default=200, description="Document chunk overlap")

    # Search Configuration
    max_search_results: int = Field(default=20, description="Maximum search results")
    similarity_threshold: float = Field(
        default=0.7, description="Similarity threshold for search"
    )

    # Background Tasks
    celery_broker_url: str = Field(
        default="redis://localhost:6379/2", description="Celery broker URL"
    )
    celery_result_backend: str = Field(
        default="redis://localhost:6379/3", description="Celery result backend"
    )

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"

    @property
    def is_development(self) -> bool:
        return self.environment.lower() == "development"


settings = Settings()
