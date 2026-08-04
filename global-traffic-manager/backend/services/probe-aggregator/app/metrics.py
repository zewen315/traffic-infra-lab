from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Gauge, generate_latest

registry = CollectorRegistry()

cache_size_gauge = Gauge(
    "probe_aggregator_cache_entries", "Number of latency entries currently cached", registry=registry
)
last_refresh_gauge = Gauge(
    "probe_aggregator_last_refresh_timestamp_seconds",
    "Unix timestamp of the last successful netsim refresh",
    registry=registry,
)
refresh_total = Counter(
    "probe_aggregator_refresh_total", "Total successful refreshes from netsim", registry=registry
)
refresh_errors_total = Counter(
    "probe_aggregator_refresh_errors_total", "Total failed refresh attempts against netsim", registry=registry
)


def render() -> tuple[bytes, str]:
    return generate_latest(registry), CONTENT_TYPE_LATEST
