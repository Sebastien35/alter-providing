import hashlib
import time

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from src.api.deps import get_routing_service, require_api_key
from src.application.metrics.service import request_counter, request_latency
from src.application.routing.service import RoutingService
from src.infrastructure.ollama.adapter import (
    ollama_chat_to_openai,
    openai_chat_to_ollama,
)

router = APIRouter()


@router.post("/chat/completions")
async def chat_completions(
    payload: dict,
    key: str = Depends(require_api_key),
    routing: RoutingService = Depends(get_routing_service),
) -> JSONResponse:
    model = payload.get("model", "qwen2.5:0.5b")
    key_hash = hashlib.sha256(key.encode()).hexdigest()[:8]

    start = time.perf_counter()
    response = await routing.chat(openai_chat_to_ollama(payload))
    elapsed = time.perf_counter() - start

    request_counter.labels(model=model, api_key_hash=key_hash).inc()
    request_latency.labels(model=model).observe(elapsed)

    return JSONResponse(content=ollama_chat_to_openai(response.json(), model))
