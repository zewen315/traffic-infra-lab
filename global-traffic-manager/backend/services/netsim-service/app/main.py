from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query

from app.fixtures import load_latency_overrides, load_prefixes, load_routing_costs
from app.latency import latency_ms
from app.schemas import LatencyEntry, PopOut, PrefixOut, ScenarioRequest
from app.state import state

_prefixes = load_prefixes()
_prefixes_by_cidr = {prefix.cidr: prefix for prefix in _prefixes}
_routing_costs = load_routing_costs()
_latency_overrides = load_latency_overrides()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    state.start()
    yield
    await state.stop()


app = FastAPI(title="netsim-service", lifespan=lifespan)


def _pop_out(pop_state) -> PopOut:
    return PopOut(
        pop_id=pop_state.fixture.pop_id,
        region=pop_state.fixture.region,
        lat=pop_state.fixture.lat,
        lon=pop_state.fixture.lon,
        ip_address=pop_state.fixture.ip_address,
        max_rps=pop_state.fixture.max_rps,
        current_rps=pop_state.current_rps,
        health=pop_state.health,
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/pops", response_model=list[PopOut])
def list_pops() -> list[PopOut]:
    return [_pop_out(pop_state) for pop_state in state.all()]


@app.get("/pops/{pop_id}", response_model=PopOut)
def get_pop(pop_id: str) -> PopOut:
    pop_state = state.get(pop_id)
    if pop_state is None:
        raise HTTPException(status_code=404, detail="Unknown pop_id")
    return _pop_out(pop_state)


@app.get("/prefixes", response_model=list[PrefixOut])
def list_prefixes() -> list[PrefixOut]:
    return [PrefixOut(cidr=prefix.cidr, region_hint=prefix.region_hint) for prefix in _prefixes]


@app.get("/latency", response_model=list[LatencyEntry])
def latency_for_prefix(prefix: str = Query(...)) -> list[LatencyEntry]:
    prefix_fixture = _prefixes_by_cidr.get(prefix)
    if prefix_fixture is None:
        raise HTTPException(status_code=404, detail="Unknown prefix")
    entries = [
        LatencyEntry(
            prefix_cidr=prefix_fixture.cidr,
            pop_id=pop_state.fixture.pop_id,
            latency_ms=latency_ms(prefix_fixture, pop_state.fixture, _routing_costs, _latency_overrides),
        )
        for pop_state in state.all()
    ]
    return sorted(entries, key=lambda entry: entry.latency_ms)


@app.get("/latency/matrix", response_model=list[LatencyEntry])
def latency_matrix() -> list[LatencyEntry]:
    return [
        LatencyEntry(
            prefix_cidr=prefix.cidr,
            pop_id=pop_state.fixture.pop_id,
            latency_ms=latency_ms(prefix, pop_state.fixture, _routing_costs, _latency_overrides),
        )
        for prefix in _prefixes
        for pop_state in state.all()
    ]


@app.post("/scenario")
def apply_scenario(body: ScenarioRequest) -> dict[str, str]:
    if body.action != "reset" and body.pop_id not in state.pops:
        raise HTTPException(status_code=404, detail="Unknown pop_id")
    state.apply_scenario(body.action, body.pop_id, body.status, body.current_rps)
    return {"status": "applied"}
