from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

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


@router.delete("/api/models/{name:path}")
async def delete_model(name: str) -> dict:
    await _admin.delete_model(name)
    return {"deleted": name}
