import hashlib
import json
import time
from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, StreamingResponse

from src.api.deps import get_routing_service, get_stats, require_api_key
from src.application.metrics.service import request_counter, request_latency
from src.application.routing.service import RoutingService
from src.domain.monitoring.stats import StatsCollector
from src.infrastructure.ollama.adapter import (
    ollama_chat_to_openai,
    openai_chat_to_ollama,
)

router = APIRouter()


@router.post("/chat/completions", response_model=None)
async def chat_completions(
    payload: dict,
    key: str = Depends(require_api_key),
    routing: RoutingService = Depends(get_routing_service),
    stats: StatsCollector = Depends(get_stats),
) -> JSONResponse | StreamingResponse:
    model = payload.get("model", "qwen2.5:0.5b")
    key_hash = hashlib.sha256(key.encode()).hexdigest()[:8]
    stats.on_start(model)
    start = time.perf_counter()

    if payload.get("stream"):
        return StreamingResponse(
            _stream(model, payload, routing, stats, key_hash, start),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    error = False
    tokens = 0
    try:
        response = await routing.chat(openai_chat_to_ollama(payload))
        body = response.json()
        tokens = body.get("eval_count", 0)
        result = ollama_chat_to_openai(body, model)
    except Exception:
        error = True
        raise
    finally:
        elapsed = time.perf_counter() - start
        stats.on_complete(model, elapsed, tokens, error=error)
        request_counter.labels(model=model, api_key_hash=key_hash).inc()
        request_latency.labels(model=model).observe(elapsed)

    return JSONResponse(content=result)


async def _stream(
    model: str,
    payload: dict,
    routing: RoutingService,
    stats: StatsCollector,
    key_hash: str,
    start: float,
) -> AsyncIterator[str]:
    """Converts Ollama NDJSON stream → OpenAI SSE stream."""
    completion_id = f"chatcmpl-{int(time.time())}"
    buf = b""
    tokens = 0
    error = False

    try:
        async for chunk in routing.chat_stream(openai_chat_to_ollama(payload)):
            buf += chunk
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                line = line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    continue

                if ev.get("done"):
                    tokens = ev.get("eval_count", 0)
                    sse = {
                        "id": completion_id,
                        "object": "chat.completion.chunk",
                        "created": int(time.time()),
                        "model": model,
                        "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                    }
                    yield f"data: {json.dumps(sse)}\n\ndata: [DONE]\n\n"
                else:
                    content = ev.get("message", {}).get("content", "")
                    sse = {
                        "id": completion_id,
                        "object": "chat.completion.chunk",
                        "created": int(time.time()),
                        "model": model,
                        "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": None}],
                    }
                    yield f"data: {json.dumps(sse)}\n\n"
    except Exception:
        error = True
        raise
    finally:
        elapsed = time.perf_counter() - start
        stats.on_complete(model, elapsed, tokens, error=error)
        request_counter.labels(model=model, api_key_hash=key_hash).inc()
        request_latency.labels(model=model).observe(elapsed)
