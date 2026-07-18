from typing import Literal

from pydantic import BaseModel

HealthStatus = Literal["healthy", "degraded", "down"]


class PopOut(BaseModel):
    pop_id: str
    region: str
    lat: float
    lon: float
    ip_address: str
    max_rps: int
    current_rps: int
    health: HealthStatus


class PrefixOut(BaseModel):
    cidr: str
    region_hint: str


class LatencyEntry(BaseModel):
    prefix_cidr: str
    pop_id: str
    latency_ms: float


class ScenarioRequest(BaseModel):
    action: Literal["set_health", "spike_load", "reset"]
    pop_id: str | None = None
    status: HealthStatus | None = None
    current_rps: int | None = None
