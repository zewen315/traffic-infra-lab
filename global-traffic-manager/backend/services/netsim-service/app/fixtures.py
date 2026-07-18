from dataclasses import dataclass
from pathlib import Path

from app.config import settings


@dataclass(frozen=True)
class PopFixture:
    pop_id: str
    region: str
    lat: float
    lon: float
    ip_address: str
    max_rps: int


@dataclass(frozen=True)
class PrefixFixture:
    cidr: str
    region_hint: str


def _rows(filename: str) -> list[list[str]]:
    path = Path(settings.fixtures_dir) / filename
    rows = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        rows.append([field.strip() for field in line.split(",")])
    return rows


def load_pops() -> list[PopFixture]:
    return [
        PopFixture(
            pop_id=pop_id,
            region=region,
            lat=float(lat),
            lon=float(lon),
            ip_address=ip_address,
            max_rps=int(max_rps),
        )
        for pop_id, region, lat, lon, ip_address, max_rps in _rows("pops.txt")
    ]


def load_prefixes() -> list[PrefixFixture]:
    return [PrefixFixture(cidr=cidr, region_hint=region_hint) for cidr, region_hint in _rows("prefixes.txt")]


def load_routing_costs() -> dict[tuple[str, str], float]:
    costs: dict[tuple[str, str], float] = {}
    for region_from, region_to, cost_ms in _rows("routing.txt"):
        cost = float(cost_ms)
        costs[(region_from, region_to)] = cost
        costs[(region_to, region_from)] = cost
    return costs


def load_latency_overrides() -> dict[tuple[str, str], float]:
    return {
        (prefix_cidr, pop_id): float(latency_ms)
        for prefix_cidr, pop_id, latency_ms in _rows("latency_overrides.txt")
    }
