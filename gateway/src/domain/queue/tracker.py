import threading


class QueueTracker:
    """Thread-safe counter of in-flight requests. This value is the primary
    autoscaling signal exposed to KEDA via Prometheus."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._depth: int = 0

    @property
    def depth(self) -> int:
        with self._lock:
            return self._depth

    def increment(self) -> None:
        with self._lock:
            self._depth += 1

    def decrement(self) -> None:
        with self._lock:
            self._depth = max(0, self._depth - 1)
