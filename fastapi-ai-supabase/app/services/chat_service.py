import openai
import anthropic
from typing import List, Dict, Any, Optional, AsyncGenerator
from loguru import logger
import asyncio

from app.config import settings
from app.models.message import Message
from app.models.conversation import Conversation


class ChatService:
    """Service for AI chat interactions."""

    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None

        # Initialize OpenAI client
        if settings.openai_api_key:
            self.openai_client = openai.AsyncOpenAI(api_key=settings.openai_api_key)

        # Initialize Anthropic client
        if settings.anthropic_api_key:
            self.anthropic_client = anthropic.AsyncAnthropic(
                api_key=settings.anthropic_api_key
            )

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
    ) -> str:
        """Generate chat completion."""
        model = model or settings.chat_model
        temperature = temperature or settings.temperature
        max_tokens = max_tokens or settings.max_tokens

        if model.startswith("gpt-"):
            return await self._openai_chat_completion(
                messages, model, temperature, max_tokens, stream
            )
        elif model.startswith("claude-"):
            return await self._anthropic_chat_completion(
                messages, model, temperature, max_tokens
            )
        else:
            raise ValueError(f"Unsupported model: {model}")

    async def chat_completion_stream(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> AsyncGenerator[str, None]:
        """Generate streaming chat completion."""
        model = model or settings.chat_model
        temperature = temperature or settings.temperature
        max_tokens = max_tokens or settings.max_tokens

        if model.startswith("gpt-"):
            async for chunk in self._openai_chat_completion_stream(
                messages, model, temperature, max_tokens
            ):
                yield chunk
        elif model.startswith("claude-"):
            # Anthropic doesn't support streaming in the same way
            # Fall back to regular completion
            response = await self._anthropic_chat_completion(
                messages, model, temperature, max_tokens
            )
            yield response
        else:
            raise ValueError(f"Unsupported model: {model}")

    async def _openai_chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
        stream: bool = False,
    ) -> str:
        """Generate OpenAI chat completion."""
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized")

        try:
            response = await self.openai_client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream,
            )

            if stream:
                content = ""
                async for chunk in response:
                    if chunk.choices[0].delta.content:
                        content += chunk.choices[0].delta.content
                return content
            else:
                return response.choices[0].message.content

        except Exception as e:
            logger.error(f"OpenAI chat completion failed: {e}")
            raise

    async def _openai_chat_completion_stream(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> AsyncGenerator[str, None]:
        """Generate streaming OpenAI chat completion."""
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized")

        try:
            response = await self.openai_client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )

            async for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error(f"OpenAI streaming chat completion failed: {e}")
            raise

    async def _anthropic_chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        """Generate Anthropic chat completion."""
        if not self.anthropic_client:
            raise ValueError("Anthropic client not initialized")

        try:
            # Convert messages format for Anthropic
            system_message = ""
            anthropic_messages = []

            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    anthropic_messages.append(
                        {"role": msg["role"], "content": msg["content"]}
                    )

            response = await self.anthropic_client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_message if system_message else None,
                messages=anthropic_messages,
            )

            return response.content[0].text

        except Exception as e:
            logger.error(f"Anthropic chat completion failed: {e}")
            raise

    def format_conversation_messages(
        self, conversation: Conversation, include_system: bool = True
    ) -> List[Dict[str, str]]:
        """Format conversation messages for AI models."""
        messages = []

        # Add system message if provided and requested
        if include_system and conversation.system_prompt:
            messages.append({"role": "system", "content": conversation.system_prompt})

        # Add conversation messages
        for message in conversation.messages:
            messages.append({"role": message.role, "content": message.content})

        return messages

    def format_context_messages(
        self,
        user_message: str,
        context_documents: List[str],
        system_prompt: Optional[str] = None,
    ) -> List[Dict[str, str]]:
        """Format messages with document context."""
        messages = []

        # Create system prompt with context
        context_prompt = system_prompt or "You are a helpful AI assistant."

        if context_documents:
            context_text = "\n\n".join(context_documents)
            context_prompt += f"\n\nUse the following context to answer the user's question:\n\n{context_text}"

        messages.append({"role": "system", "content": context_prompt})

        messages.append({"role": "user", "content": user_message})

        return messages

    async def analyze_image(
        self,
        image_url: str,
        prompt: str = "Describe this image in detail.",
        model: Optional[str] = None,
    ) -> str:
        """Analyze an image using vision models."""
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized")

        model = model or settings.vision_model

        try:
            response = await self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": image_url}},
                        ],
                    }
                ],
                max_tokens=settings.max_tokens,
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Image analysis failed: {e}")
            raise

    async def summarize_text(
        self, text: str, max_length: int = 200, model: Optional[str] = None
    ) -> str:
        """Summarize text using AI."""
        model = model or settings.chat_model

        prompt = f"Summarize the following text in approximately {max_length} words:\n\n{text}"

        messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant that creates concise summaries.",
            },
            {"role": "user", "content": prompt},
        ]

        return await self.chat_completion(messages, model=model)

    async def extract_keywords(
        self, text: str, max_keywords: int = 10, model: Optional[str] = None
    ) -> List[str]:
        """Extract keywords from text using AI."""
        model = model or settings.chat_model

        prompt = f"Extract up to {max_keywords} important keywords from the following text. Return only the keywords separated by commas:\n\n{text}"

        messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant that extracts keywords from text.",
            },
            {"role": "user", "content": prompt},
        ]

        response = await self.chat_completion(messages, model=model)

        # Parse keywords from response
        keywords = [kw.strip() for kw in response.split(",")]
        return keywords[:max_keywords]

    async def classify_content(
        self, text: str, categories: List[str], model: Optional[str] = None
    ) -> str:
        """Classify content into predefined categories."""
        model = model or settings.chat_model

        categories_str = ", ".join(categories)
        prompt = f"Classify the following text into one of these categories: {categories_str}\n\nReturn only the category name.\n\nText: {text}"

        messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant that classifies text into categories.",
            },
            {"role": "user", "content": prompt},
        ]

        response = await self.chat_completion(messages, model=model)

        # Find the best matching category
        response_lower = response.lower().strip()
        for category in categories:
            if category.lower() in response_lower:
                return category

        return categories[0]  # Default to first category

    async def health_check(self) -> dict:
        """Check the health of chat services."""
        status = {
            "openai_available": self.openai_client is not None,
            "anthropic_available": self.anthropic_client is not None,
        }

        # Test OpenAI if available
        if self.openai_client:
            try:
                test_response = await self.chat_completion(
                    [{"role": "user", "content": "Hello"}]
                )
                status["openai_working"] = len(test_response) > 0
            except Exception as e:
                status["openai_working"] = False
                status["openai_error"] = str(e)

        return status


# Global chat service instance
chat_service = ChatService()
