from fastapi import FastAPI, HTTPException, Response

from app import metrics
from app.schemas import (
    AsLinkOut,
    AsnOut,
    LatencyEntryOut,
    PeeringOut,
    PopOut,
    PrefixOut,
    ScenarioRequest,
    TrafficEntryOut,
)
from app.state import state

# Browser-facing REST API for the netsim control dashboard - internal
# services talk to netsim over gRPC instead (see app/grpc_server.py). Same
# underlying state, two front doors.
app = FastAPI(title="netsim-service (REST)")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/metrics")
def metrics_endpoint() -> Response:
    body, content_type = metrics.render()
    return Response(content=body, media_type=content_type)


@app.get("/pops", response_model=list[PopOut])
def list_pops() -> list[PopOut]:
    return [
        PopOut(pop_id=pop.pop_id, region=pop.region, ip_address=pop.ip_address, max_rps=pop.max_rps, health=state.health[pop.pop_id])
        for pop in state.pops
    ]


@app.get("/asns", response_model=list[AsnOut])
def list_asns() -> list[AsnOut]:
    return [AsnOut(asn=asn.asn, name=asn.name) for asn in state.asns]


@app.get("/peering", response_model=list[PeeringOut])
def list_peering() -> list[PeeringOut]:
    return [PeeringOut(asn=s.asn, pop_id=s.pop_id, max_bps=s.max_bps) for s in state.peering]


@app.get("/as-links", response_model=list[AsLinkOut])
def list_as_links() -> list[AsLinkOut]:
    return [AsLinkOut(asn_a=link.asn_a, asn_b=link.asn_b) for link in state.as_links]


@app.get("/prefixes", response_model=list[PrefixOut])
def list_prefixes() -> list[PrefixOut]:
    return [PrefixOut(cidr=p.cidr, asn=p.asn) for p in state.prefixes]


@app.get("/latency/matrix", response_model=list[LatencyEntryOut])
def latency_matrix() -> list[LatencyEntryOut]:
    return [
        LatencyEntryOut(prefix_cidr=e.prefix_cidr, pop_id=e.pop_id, latency_ms=e.latency_ms) for e in state.latency
    ]


@app.get("/latency", response_model=list[LatencyEntryOut])
def latency_for_prefix(prefix: str) -> list[LatencyEntryOut]:
    entries = [e for e in state.latency if e.prefix_cidr == prefix]
    if not entries:
        raise HTTPException(status_code=404, detail="Unknown prefix")
    return sorted(
        [LatencyEntryOut(prefix_cidr=e.prefix_cidr, pop_id=e.pop_id, latency_ms=e.latency_ms) for e in entries],
        key=lambda e: e.latency_ms,
    )


@app.get("/traffic/current", response_model=list[TrafficEntryOut])
def current_traffic() -> list[TrafficEntryOut]:
    return [
        TrafficEntryOut(
            prefix_cidr=prefix_cidr,
            current_rps=rps,
            peak_rps=peak_rps,
            peak_hour_utc=peak_hour_utc,
            overridden=overridden,
        )
        for prefix_cidr, rps, peak_rps, peak_hour_utc, overridden in state.current_traffic()
    ]


@app.post("/scenario")
def apply_scenario(body: ScenarioRequest) -> dict[str, str]:
    try:
        state.apply_scenario(
            action=body.action,
            pop_id=body.pop_id or "",
            status=body.status or "",
            prefix_cidr=body.prefix_cidr or "",
            override_rps=body.override_rps or 0.0,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"status": "applied"}
