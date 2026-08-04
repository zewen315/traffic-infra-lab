import asyncio

import uvicorn

from app.cache import cache
from app.config import settings
from app.grpc_server import serve_grpc
from app.http_app import app as http_app


async def main() -> None:
    cache.start()
    await cache.refresh_once()  # block startup on one successful fetch so readiness is meaningful

    grpc_server = await serve_grpc(settings.grpc_port)

    uvicorn_config = uvicorn.Config(http_app, host="0.0.0.0", port=settings.http_port, log_level="info")
    uvicorn_server = uvicorn.Server(uvicorn_config)

    try:
        await asyncio.gather(grpc_server.wait_for_termination(), uvicorn_server.serve())
    finally:
        await grpc_server.stop(grace=None)
        await cache.stop()


if __name__ == "__main__":
    asyncio.run(main())
