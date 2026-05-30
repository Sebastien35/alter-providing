from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

from src.application.auth.service import AuthService
from src.application.routing.service import RoutingService
from src.domain.monitoring.stats import StatsCollector
from src.domain.queue.tracker import QueueTracker
from src.infrastructure.config import get_settings

_settings = get_settings()
_queue = QueueTracker()
_auth = AuthService(_settings)
_router = RoutingService(_settings, _queue)
_stats = StatsCollector()

api_key_header = APIKeyHeader(name="Authorization", auto_error=False)


def get_queue() -> QueueTracker:
    return _queue


def get_routing_service() -> RoutingService:
    return _router


def get_stats() -> StatsCollector:
    return _stats


def require_api_key(
    raw: str | None = Security(api_key_header),
) -> str:
    key = (raw or "").removeprefix("Bearer ").strip()
    if not _auth.is_valid(key):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    return key
