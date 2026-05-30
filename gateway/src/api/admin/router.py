from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

from src.api.deps import get_stats
from src.application.admin.service import AdminService
from src.infrastructure.config import get_settings

_settings = get_settings()
_admin = AdminService(_settings.ollama_url)

_templates = Jinja2Templates(directory=str(Path(__file__).parent.parent / "templates"))

router = APIRouter(prefix="/admin")


@router.get("", response_class=HTMLResponse, include_in_schema=False)
async def admin_ui(request: Request) -> HTMLResponse:
    return _templates.TemplateResponse(request=request, name="admin.html")


@router.get("/api/system")
async def system_info() -> dict:
    r = await _admin.get_resources()
    return {
        "total_ram_mb": r.total_ram_mb,
        "available_ram_mb": r.available_ram_mb,
        "used_ram_mb": r.used_ram_mb,
        "ram_usage_pct": r.ram_usage_pct,
        "cpu_count": r.cpu_count,
        "cpu_freq_mhz": r.cpu_freq_mhz,
    }


@router.get("/api/catalog")
async def catalog() -> list[dict]:
    entries = await _admin.get_catalog()
    return [
        {
            "name": e.model.name,
            "family": e.model.family,
            "params": e.model.params,
            "ram_mb": e.model.ram_mb,
            "description": e.model.description,
            "tags": e.model.tags,
            "installed": e.installed,
            "fit": e.fit.value,
        }
        for e in entries
    ]


@router.post("/api/models/{name:path}/pull")
async def pull_model(name: str) -> StreamingResponse:
    return StreamingResponse(
        _admin.pull_stream(name),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/api/monitoring")
async def monitoring() -> dict:
    loaded = await _admin.get_loaded_models()
    loaded_names = {m["name"] for m in loaded}
    loaded_map = {m["name"]: m for m in loaded}

    stats_collector = get_stats()
    stats_by_model = {s.model: s for s in stats_collector.all()}

    # Union of models that are loaded OR have stats
    all_models = loaded_names | stats_by_model.keys()

    result = []
    for name in sorted(all_models):
        s = stats_by_model.get(name)
        lm = loaded_map.get(name)
        result.append({
            "model": name,
            "loaded": name in loaded_names,
            "size_mb": lm["size_mb"] if lm else None,
            "expires_at": lm["expires_at"] if lm else None,
            "total_requests": s.total_requests if s else 0,
            "active_requests": s.active_requests if s else 0,
            "completed_requests": s.completed_requests if s else 0,
            "error_count": s.error_count if s else 0,
            "total_tokens": s.total_tokens if s else 0,
            "avg_latency_s": s.avg_latency_s if s else 0.0,
            "tokens_per_second": s.tokens_per_second if s else 0.0,
            "last_used_ts": s.last_used_ts if s else None,
        })

    return {"models": result}


@router.delete("/api/models/{name:path}")
async def delete_model(name: str) -> dict:
    await _admin.delete_model(name)
    return {"deleted": name}
