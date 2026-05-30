import time
from dataclasses import dataclass, field


@dataclass
class ModelStats:
    model: str
    total_requests: int = 0
    active_requests: int = 0
    error_count: int = 0
    total_tokens: int = 0
    total_latency_s: float = 0.0
    last_used_ts: float | None = None

    @property
    def completed_requests(self) -> int:
        return self.total_requests - self.active_requests

    @property
    def avg_latency_s(self) -> float:
        if self.completed_requests == 0:
            return 0.0
        return round(self.total_latency_s / self.completed_requests, 2)

    @property
    def tokens_per_second(self) -> float:
        if self.total_latency_s == 0:
            return 0.0
        return round(self.total_tokens / self.total_latency_s, 1)


class StatsCollector:
    """Accumulates per-model request metrics in memory.
    Safe for single-threaded asyncio use (no preemption between awaits)."""

    def __init__(self) -> None:
        self._stats: dict[str, ModelStats] = {}

    def on_start(self, model: str) -> None:
        if model not in self._stats:
            self._stats[model] = ModelStats(model=model)
        s = self._stats[model]
        s.total_requests += 1
        s.active_requests += 1

    def on_complete(
        self, model: str, latency_s: float, tokens: int, error: bool = False
    ) -> None:
        s = self._stats.get(model)
        if not s:
            return
        s.active_requests = max(0, s.active_requests - 1)
        s.total_latency_s += latency_s
        s.total_tokens += tokens
        if error:
            s.error_count += 1
        s.last_used_ts = time.time()

    def all(self) -> list[ModelStats]:
        return list(self._stats.values())
