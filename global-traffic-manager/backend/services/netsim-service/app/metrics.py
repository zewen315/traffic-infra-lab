from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Gauge, generate_latest

from app.state import state

registry = CollectorRegistry()

pop_health_gauge = Gauge(
    "netsim_pop_health",
    "PoP health as a number: 1.0 healthy, 0.5 degraded, 0.0 down",
    ["pop_id"],
    registry=registry,
)
prefix_current_rps_gauge = Gauge(
    "netsim_prefix_current_rps",
    "Current simulated demand for a prefix (peak_rps * diurnal curve, or scenario override)",
    ["prefix_cidr"],
    registry=registry,
)

_HEALTH_VALUE = {"healthy": 1.0, "degraded": 0.5, "down": 0.0}


def refresh() -> None:
    for pop in state.pops:
        pop_health_gauge.labels(pop_id=pop.pop_id).set(_HEALTH_VALUE[state.health[pop.pop_id]])
    for prefix_cidr, rps, _peak_rps, _peak_hour_utc, _overridden in state.current_traffic():
        prefix_current_rps_gauge.labels(prefix_cidr=prefix_cidr).set(rps)


def render() -> tuple[bytes, str]:
    refresh()
    return generate_latest(registry), CONTENT_TYPE_LATEST
