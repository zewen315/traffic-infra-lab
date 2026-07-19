from dataclasses import dataclass
from pathlib import Path

from app.config import settings


@dataclass(frozen=True)
class PopFixture:
    pop_id: str
    region: str
    ip_address: str
    max_rps: int


@dataclass(frozen=True)
class AsnFixture:
    asn: str
    name: str


@dataclass(frozen=True)
class PeeringFixture:
    asn: str
    pop_id: str
    max_bps: int


@dataclass(frozen=True)
class AsLinkFixture:
    asn_a: str
    asn_b: str


@dataclass(frozen=True)
class PrefixFixture:
    cidr: str
    asn: str


@dataclass(frozen=True)
class LatencyFixture:
    prefix_cidr: str
    pop_id: str
    latency_ms: float


@dataclass(frozen=True)
class TrafficFixture:
    prefix_cidr: str
    peak_rps: float
    peak_hour_utc: int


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
        PopFixture(pop_id=pop_id, region=region, ip_address=ip_address, max_rps=int(max_rps))
        for pop_id, region, ip_address, max_rps in _rows("pops.txt")
    ]


def load_asns() -> list[AsnFixture]:
    return [AsnFixture(asn=asn, name=name) for asn, name in _rows("asns.txt")]


def load_peering() -> list[PeeringFixture]:
    return [
        PeeringFixture(asn=asn, pop_id=pop_id, max_bps=int(max_bps))
        for asn, pop_id, max_bps in _rows("peering.txt")
    ]


def load_as_links() -> list[AsLinkFixture]:
    return [AsLinkFixture(asn_a=asn_a, asn_b=asn_b) for asn_a, asn_b in _rows("as_links.txt")]


def load_prefixes() -> list[PrefixFixture]:
    return [PrefixFixture(cidr=cidr, asn=asn) for cidr, asn in _rows("prefixes.txt")]


def load_latency() -> list[LatencyFixture]:
    return [
        LatencyFixture(prefix_cidr=prefix_cidr, pop_id=pop_id, latency_ms=float(latency_ms))
        for prefix_cidr, pop_id, latency_ms in _rows("latency.txt")
    ]


def load_traffic() -> list[TrafficFixture]:
    return [
        TrafficFixture(prefix_cidr=prefix_cidr, peak_rps=float(peak_rps), peak_hour_utc=int(peak_hour_utc))
        for prefix_cidr, peak_rps, peak_hour_utc in _rows("traffic.txt")
    ]
