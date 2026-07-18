import random
import zlib

from app.fixtures import PopFixture, PrefixFixture

JITTER_RANGE_MS = 4.0
MIN_LATENCY_MS = 1.0


def _deterministic_jitter(prefix_cidr: str, pop_id: str) -> float:
    # zlib.crc32 (unlike Python's built-in hash()) is stable across process
    # restarts, so the same prefix/pop pair always gets the same "measured"
    # latency - demo runs are reproducible instead of re-rolling every boot.
    seed = zlib.crc32(f"{prefix_cidr}:{pop_id}".encode())
    return random.Random(seed).uniform(-JITTER_RANGE_MS, JITTER_RANGE_MS)


def latency_ms(
    prefix: PrefixFixture,
    pop: PopFixture,
    routing_costs: dict[tuple[str, str], float],
    overrides: dict[tuple[str, str], float],
) -> float:
    override = overrides.get((prefix.cidr, pop.pop_id))
    if override is not None:
        return override

    base = routing_costs[(prefix.region_hint, pop.region)]
    return max(MIN_LATENCY_MS, base + _deterministic_jitter(prefix.cidr, pop.pop_id))
