from fastapi import FastAPI, HTTPException, Response

from app import metrics
from app.cache import cache

# probe-aggregator's real API is gRPC (see app/grpc_server.py) - this HTTP
# app exists only for ops surface: Docker healthchecks and Prometheus
# scraping, neither of which speak gRPC by default.
app = FastAPI(title="probe-aggregator (ops)")


@app.get("/health")
def health() -> dict[str, str]:
    # Non-200 until the first successful netsim fetch, so a Docker
    # healthcheck (and depends_on: condition: service_healthy) can tell
    # "process is running" from "actually has data to serve."
    if cache.last_refresh_ts is None:
        raise HTTPException(status_code=503, detail="starting")
    return {"status": "ok"}


@app.get("/metrics")
def metrics_endpoint() -> Response:
    body, content_type = metrics.render()
    return Response(content=body, media_type=content_type)
