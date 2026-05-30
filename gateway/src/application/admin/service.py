from dataclasses import dataclass
from typing import AsyncIterator

import httpx

from src.domain.model.catalog import Fit, ModelInfo, list_models
from src.domain.system.resources import SystemResources
from src.infrastructure.system.reader import read_system_resources


@dataclass
class CatalogEntry:
    model: ModelInfo
    installed: bool
    fit: Fit


class AdminService:
    def __init__(self, ollama_url: str) -> None:
        self._ollama_url = ollama_url
        self._client = httpx.AsyncClient(timeout=30)

    async def get_resources(self) -> SystemResources:
        return read_system_resources()

    async def get_installed_model_names(self) -> set[str]:
        try:
            r = await self._client.get(f"{self._ollama_url}/api/tags")
            r.raise_for_status()
            return {m["name"] for m in r.json().get("models", [])}
        except Exception:
            return set()

    async def get_catalog(self) -> list[CatalogEntry]:
        resources = read_system_resources()
        installed = await self.get_installed_model_names()
        return [
            CatalogEntry(
                model=m,
                installed=m.name in installed,
                fit=m.fit(resources.available_ram_mb),
            )
            for m in list_models()
        ]

    async def pull_stream(self, name: str) -> AsyncIterator[str]:
        """Yields Ollama pull progress lines as SSE data strings."""
        async with self._client.stream(
            "POST",
            f"{self._ollama_url}/api/pull",
            json={"name": name},
            timeout=600,
        ) as response:
            async for line in response.aiter_lines():
                if line:
                    yield f"data: {line}\n\n"
        yield "data: {\"status\":\"done\"}\n\n"

    async def get_loaded_models(self) -> list[dict]:
        """Returns models currently loaded in Ollama RAM (from /api/ps)."""
        try:
            r = await self._client.get(f"{self._ollama_url}/api/ps")
            r.raise_for_status()
            return [
                {
                    "name": m["name"],
                    "size_mb": m.get("size", 0) // (1024 * 1024),
                    "expires_at": m.get("expires_at"),
                }
                for m in r.json().get("models", [])
            ]
        except Exception:
            return []

    async def delete_model(self, name: str) -> None:
        r = await self._client.request(
            "DELETE",
            f"{self._ollama_url}/api/delete",
            json={"name": name},
        )
        r.raise_for_status()

    async def aclose(self) -> None:
        await self._client.aclose()
