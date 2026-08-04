import asyncio
import logging
import time
from collections import defaultdict

from app import metrics
from app.config import settings
from app.gen.netsim_pb2 import LatencyEntry
from app.netsim_client import fetch_latency_matrix

logger = logging.getLogger(__name__)


class LatencyCache:
    """Polls netsim-service on an interval and serves from the last
    successful fetch, rather than proxying every candidates-builder call
    straight through to netsim. Decouples candidates-builder's read latency
    from netsim's, and means a slow/failed netsim scrape doesn't directly
    fail every caller - it just serves slightly stale data instead."""

    def __init__(self) -> None:
        self._entries: list[LatencyEntry] = []
        self._by_prefix: dict[str, list[LatencyEntry]] = defaultdict(list)
        self.last_refresh_ts: float | None = None
        self.last_refresh_error: str | None = None
        self.refresh_count = 0
        self.error_count = 0
        self._task: asyncio.Task | None = None

    def all_entries(self) -> list[LatencyEntry]:
        return self._entries

    def entries_for_prefix(self, prefix_cidr: str) -> list[LatencyEntry]:
        return self._by_prefix.get(prefix_cidr, [])

    async def refresh_once(self) -> None:
        try:
            entries = await fetch_latency_matrix()
        except Exception as exc:  # noqa: BLE001 - report any failure, keep serving stale cache
            self.error_count += 1
            self.last_refresh_error = str(exc)
            metrics.refresh_errors_total.inc()
            logger.warning("netsim latency refresh failed: %s", exc)
            return

        by_prefix: dict[str, list[LatencyEntry]] = defaultdict(list)
        for entry in entries:
            by_prefix[entry.prefix_cidr].append(entry)

        self._entries = entries
        self._by_prefix = by_prefix
        self.last_refresh_ts = time.time()
        self.last_refresh_error = None
        self.refresh_count += 1

        metrics.refresh_total.inc()
        metrics.cache_size_gauge.set(len(entries))
        metrics.last_refresh_gauge.set(self.last_refresh_ts)

    async def run_forever(self) -> None:
        while True:
            await self.refresh_once()
            await asyncio.sleep(settings.refresh_interval_seconds)

    def start(self) -> None:
        self._task = asyncio.create_task(self.run_forever())

    async def stop(self) -> None:
        if self._task is not None:
            self._task.cancel()


cache = LatencyCache()
