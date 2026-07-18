import asyncio
import random

from app.config import settings
from app.fixtures import PopFixture, load_pops
from app.schemas import HealthStatus

BASELINE_LOAD_FRACTION = 0.4
DRIFT_FLOOR_FRACTION = 0.1
DRIFT_CEILING_FRACTION = 0.85


class PopState:
    def __init__(self, fixture: PopFixture):
        self.fixture = fixture
        self.current_rps = round(fixture.max_rps * BASELINE_LOAD_FRACTION)
        self.health: HealthStatus = "healthy"

    def reset(self) -> None:
        self.current_rps = round(self.fixture.max_rps * BASELINE_LOAD_FRACTION)
        self.health = "healthy"


class NetworkState:
    """Live, mutable PoP state. Fixtures (app.fixtures) are the immutable
    ground truth loaded from disk; this holds what "changes at runtime" -
    the two levers netsim exposes for demos: capacity drift (automatic,
    small) and health/load (manual, via POST /scenario)."""

    def __init__(self) -> None:
        self.pops: dict[str, PopState] = {fixture.pop_id: PopState(fixture) for fixture in load_pops()}
        self._drift_task: asyncio.Task | None = None

    def get(self, pop_id: str) -> PopState | None:
        return self.pops.get(pop_id)

    def all(self) -> list[PopState]:
        return list(self.pops.values())

    def apply_scenario(
        self,
        action: str,
        pop_id: str | None,
        status: HealthStatus | None,
        current_rps: int | None,
    ) -> None:
        if action == "reset":
            for pop in self.pops.values():
                pop.reset()
            return

        assert pop_id is not None
        pop = self.pops[pop_id]
        if action == "set_health":
            assert status is not None
            pop.health = status
        elif action == "spike_load":
            assert current_rps is not None
            pop.current_rps = current_rps

    def _drift_once(self) -> None:
        for pop in self.pops.values():
            span = pop.fixture.max_rps * settings.drift_fraction
            floor = pop.fixture.max_rps * DRIFT_FLOOR_FRACTION
            ceiling = pop.fixture.max_rps * DRIFT_CEILING_FRACTION
            pop.current_rps = round(min(ceiling, max(floor, pop.current_rps + random.uniform(-span, span))))

    async def run_drift_loop(self) -> None:
        while True:
            await asyncio.sleep(settings.drift_interval_seconds)
            self._drift_once()

    def start(self) -> None:
        self._drift_task = asyncio.create_task(self.run_drift_loop())

    async def stop(self) -> None:
        if self._drift_task is not None:
            self._drift_task.cancel()


state = NetworkState()
