from typing import Literal

from app.fixtures import (
    load_as_links,
    load_asns,
    load_latency,
    load_peering,
    load_pops,
    load_prefixes,
    load_traffic,
)
from app.traffic import current_rps

HealthStatus = Literal["healthy", "degraded", "down"]


class NetworkState:
    """Live, mutable netsim state. Fixtures are the immutable ground truth
    loaded from disk; this holds what actually changes at runtime - health
    (mutable, scenario-driven) and per-prefix traffic overrides (mutable,
    scenario-driven, otherwise the diurnal curve is just evaluated live from
    the fixture's peak_rps/peak_hour_utc - see app.traffic). There is
    deliberately no capacity-drift background task: current load is derived
    downstream by load-provider + allocator, not simulated here."""

    def __init__(self) -> None:
        self.pops = load_pops()
        self.asns = load_asns()
        self.peering = load_peering()
        self.as_links = load_as_links()
        self.prefixes = load_prefixes()
        self.latency = load_latency()
        self.traffic = load_traffic()

        self._pop_ids = {pop.pop_id for pop in self.pops}
        self._prefix_cidrs = {prefix.cidr for prefix in self.prefixes}
        self._traffic_by_prefix = {entry.prefix_cidr: entry for entry in self.traffic}

        self.health: dict[str, HealthStatus] = {pop.pop_id: "healthy" for pop in self.pops}
        self.traffic_overrides: dict[str, float] = {}

    def pop_exists(self, pop_id: str) -> bool:
        return pop_id in self._pop_ids

    def prefix_exists(self, prefix_cidr: str) -> bool:
        return prefix_cidr in self._prefix_cidrs

    def current_traffic(self) -> list[tuple[str, float, float, int, bool]]:
        """Returns (prefix_cidr, current_rps, peak_rps, peak_hour_utc, overridden) per prefix."""
        results = []
        for entry in self.traffic:
            if entry.prefix_cidr in self.traffic_overrides:
                results.append(
                    (entry.prefix_cidr, self.traffic_overrides[entry.prefix_cidr], entry.peak_rps, entry.peak_hour_utc, True)
                )
            else:
                rps = current_rps(entry.peak_rps, entry.peak_hour_utc)
                results.append((entry.prefix_cidr, rps, entry.peak_rps, entry.peak_hour_utc, False))
        return results

    def apply_scenario(
        self,
        action: str,
        pop_id: str,
        status: str,
        prefix_cidr: str,
        override_rps: float,
    ) -> None:
        if action == "reset":
            self.health = {pop.pop_id: "healthy" for pop in self.pops}
            self.traffic_overrides = {}
        elif action == "set_health":
            if not self.pop_exists(pop_id):
                raise ValueError(f"Unknown pop_id: {pop_id}")
            if status not in ("healthy", "degraded", "down"):
                raise ValueError(f"Invalid status: {status}")
            self.health[pop_id] = status  # type: ignore[assignment]
        elif action == "spike_traffic":
            if not self.prefix_exists(prefix_cidr):
                raise ValueError(f"Unknown prefix_cidr: {prefix_cidr}")
            self.traffic_overrides[prefix_cidr] = override_rps
        else:
            raise ValueError(f"Unknown action: {action}")


state = NetworkState()
