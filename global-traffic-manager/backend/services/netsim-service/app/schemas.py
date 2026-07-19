from typing import Literal

from pydantic import BaseModel

HealthStatus = Literal["healthy", "degraded", "down"]


class PopOut(BaseModel):
    pop_id: str
    region: str
    ip_address: str
    max_rps: int
    health: HealthStatus


class AsnOut(BaseModel):
    asn: str
    name: str


class PeeringOut(BaseModel):
    asn: str
    pop_id: str
    max_bps: int


class AsLinkOut(BaseModel):
    asn_a: str
    asn_b: str


class PrefixOut(BaseModel):
    cidr: str
    asn: str


class LatencyEntryOut(BaseModel):
    prefix_cidr: str
    pop_id: str
    latency_ms: float


class TrafficEntryOut(BaseModel):
    prefix_cidr: str
    current_rps: float
    peak_rps: float
    peak_hour_utc: int
    overridden: bool


class ScenarioRequest(BaseModel):
    action: Literal["set_health", "spike_traffic", "reset"]
    pop_id: str | None = None
    status: HealthStatus | None = None
    prefix_cidr: str | None = None
    override_rps: float | None = None
