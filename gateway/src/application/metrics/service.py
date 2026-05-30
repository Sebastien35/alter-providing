from prometheus_client import Counter, Gauge, Histogram

queue_depth_gauge = Gauge(
    "queue_depth",
    "Number of requests currently in flight (primary KEDA autoscaling signal)",
)

request_counter = Counter(
    "gateway_requests_total",
    "Total requests received",
    ["model", "api_key_hash"],
)

request_latency = Histogram(
    "gateway_request_latency_seconds",
    "End-to-end request latency",
    ["model"],
    buckets=[1, 5, 15, 30, 60, 120, 300],
)


def sync_queue_depth(depth: int) -> None:
    queue_depth_gauge.set(depth)
