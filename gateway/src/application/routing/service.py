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
        self._queue.increment()
        try:
            return await self._client.post(
                f"{self._ollama_url}/api/chat",
                json=payload,
            )
        finally:
            self._queue.decrement()

    async def generate(self, payload: dict) -> httpx.Response:
        self._queue.increment()
        try:
            return await self._client.post(
                f"{self._ollama_url}/api/generate",
                json=payload,
            )
        finally:
            self._queue.decrement()

    async def list_models(self) -> httpx.Response:
        return await self._client.get(f"{self._ollama_url}/api/tags")

    async def aclose(self) -> None:
        await self._client.aclose()
