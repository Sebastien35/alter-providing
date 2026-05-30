from collections.abc import AsyncIterator

import httpx
from src.domain.queue.tracker import QueueTracker
from src.infrastructure.config import Settings


class RoutingService:
    """Forwards requests to the Ollama backend, tracking queue depth."""

    def __init__(self, settings: Settings, queue: QueueTracker) -> None:
        self._ollama_url = settings.ollama_url
        self._queue = queue
        self._client = httpx.AsyncClient(timeout=300)

    async def chat(self, payload: dict) -> httpx.Response:
        """Non-streaming chat — forces stream:false so Ollama returns one JSON object."""
        payload = {**payload, "stream": False}
        self._queue.increment()
        try:
            return await self._client.post(
                f"{self._ollama_url}/api/chat",
                json=payload,
            )
        finally:
            self._queue.decrement()

    async def chat_stream(self, payload: dict) -> AsyncIterator[bytes]:
        """Streaming chat — yields raw NDJSON bytes from Ollama."""
        payload = {**payload, "stream": True}
        self._queue.increment()
        try:
            async with self._client.stream(
                "POST",
                f"{self._ollama_url}/api/chat",
                json=payload,
                timeout=300,
            ) as response:
                async for chunk in response.aiter_bytes():
                    yield chunk
        finally:
            self._queue.decrement()

    async def list_models(self) -> httpx.Response:
        return await self._client.get(f"{self._ollama_url}/api/tags")

    async def aclose(self) -> None:
        await self._client.aclose()
