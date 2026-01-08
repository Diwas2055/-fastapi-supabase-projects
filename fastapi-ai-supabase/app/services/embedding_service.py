import openai
from sentence_transformers import SentenceTransformer
from typing import List, Optional
import numpy as np
from loguru import logger
import asyncio
from functools import lru_cache

from app.config import settings


class EmbeddingService:
    """Service for generating text embeddings using various models."""

    def __init__(self):
        self.openai_client = None
        self.local_model = None

        # Initialize OpenAI client if API key is provided
        if settings.openai_api_key:
            openai.api_key = settings.openai_api_key
            self.openai_client = openai

        # Initialize local model
        self._init_local_model()

    def _init_local_model(self):
        """Initialize local embedding model."""
        try:
            self.local_model = SentenceTransformer(settings.local_embedding_model)
            logger.info(
                f"Loaded local embedding model: {settings.local_embedding_model}"
            )
        except Exception as e:
            logger.error(f"Failed to load local embedding model: {e}")
            self.local_model = None

    async def generate_embedding(
        self, text: str, model: Optional[str] = None, use_local: bool = False
    ) -> List[float]:
        """Generate embedding for a single text."""
        if use_local or not self.openai_client:
            return await self._generate_local_embedding(text)
        else:
            return await self._generate_openai_embedding(text, model)

    async def generate_embeddings(
        self,
        texts: List[str],
        model: Optional[str] = None,
        use_local: bool = False,
        batch_size: int = 100,
    ) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        if not texts:
            return []

        embeddings = []

        # Process in batches
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]

            if use_local or not self.openai_client:
                batch_embeddings = await self._generate_local_embeddings(batch)
            else:
                batch_embeddings = await self._generate_openai_embeddings(batch, model)

            embeddings.extend(batch_embeddings)

        return embeddings

    async def _generate_openai_embedding(
        self, text: str, model: Optional[str] = None
    ) -> List[float]:
        """Generate embedding using OpenAI API."""
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized")

        model = model or settings.embedding_model

        try:
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.openai_client.embeddings.create(input=text, model=model),
            )

            return response.data[0].embedding

        except Exception as e:
            logger.error(f"OpenAI embedding generation failed: {e}")
            # Fallback to local model
            return await self._generate_local_embedding(text)

    async def _generate_openai_embeddings(
        self, texts: List[str], model: Optional[str] = None
    ) -> List[List[float]]:
        """Generate embeddings using OpenAI API for multiple texts."""
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized")

        model = model or settings.embedding_model

        try:
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.openai_client.embeddings.create(input=texts, model=model),
            )

            return [item.embedding for item in response.data]

        except Exception as e:
            logger.error(f"OpenAI batch embedding generation failed: {e}")
            # Fallback to local model
            return await self._generate_local_embeddings(texts)

    async def _generate_local_embedding(self, text: str) -> List[float]:
        """Generate embedding using local model."""
        if not self.local_model:
            raise ValueError("Local embedding model not available")

        try:
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            embedding = await loop.run_in_executor(
                None, lambda: self.local_model.encode(text)
            )

            return embedding.tolist()

        except Exception as e:
            logger.error(f"Local embedding generation failed: {e}")
            raise

    async def _generate_local_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using local model for multiple texts."""
        if not self.local_model:
            raise ValueError("Local embedding model not available")

        try:
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            embeddings = await loop.run_in_executor(
                None, lambda: self.local_model.encode(texts)
            )

            return embeddings.tolist()

        except Exception as e:
            logger.error(f"Local batch embedding generation failed: {e}")
            raise

    def calculate_similarity(
        self, embedding1: List[float], embedding2: List[float]
    ) -> float:
        """Calculate cosine similarity between two embeddings."""
        try:
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)

            # Cosine similarity
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)

            if norm1 == 0 or norm2 == 0:
                return 0.0

            similarity = dot_product / (norm1 * norm2)
            return float(similarity)

        except Exception as e:
            logger.error(f"Similarity calculation failed: {e}")
            return 0.0

    @lru_cache(maxsize=1000)
    def get_model_dimension(self, model: str) -> int:
        """Get the dimension of an embedding model."""
        model_dimensions = {
            "text-embedding-ada-002": 1536,
            "text-embedding-3-small": 1536,
            "text-embedding-3-large": 3072,
            "sentence-transformers/all-MiniLM-L6-v2": 384,
            "sentence-transformers/all-mpnet-base-v2": 768,
        }

        return model_dimensions.get(model, settings.vector_dimension)

    async def health_check(self) -> dict:
        """Check the health of embedding services."""
        status = {
            "openai_available": self.openai_client is not None,
            "local_model_available": self.local_model is not None,
            "local_model_name": (
                settings.local_embedding_model if self.local_model else None
            ),
        }

        # Test local model if available
        if self.local_model:
            try:
                test_embedding = await self._generate_local_embedding("test")
                status["local_model_working"] = len(test_embedding) > 0
                status["local_model_dimension"] = len(test_embedding)
            except Exception as e:
                status["local_model_working"] = False
                status["local_model_error"] = str(e)

        return status


# Global embedding service instance
embedding_service = EmbeddingService()
