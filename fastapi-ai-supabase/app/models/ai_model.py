from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB
from typing import Dict, Any

from app.database import Base


class AIModel(Base):
    __tablename__ = "ai_models"

    # Model information
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    model_type: Mapped[str] = mapped_column(String(50), nullable=False)

    # Configuration
    config: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    def __repr__(self) -> str:
        return f"<AIModel(id={self.id}, name={self.name}, provider={self.provider})>"

    @property
    def is_chat_model(self) -> bool:
        return self.model_type == "chat"

    @property
    def is_embedding_model(self) -> bool:
        return self.model_type == "embedding"

    @property
    def is_vision_model(self) -> bool:
        return self.model_type == "vision"

    @property
    def max_tokens(self) -> int:
        return self.config.get("max_tokens", 4000)

    @property
    def temperature(self) -> float:
        return self.config.get("temperature", 0.7)

    @property
    def dimensions(self) -> int:
        return self.config.get("dimensions", 1536)
