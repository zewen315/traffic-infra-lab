import grpc

from app.config import settings
from app.gen import netsim_pb2, netsim_pb2_grpc


async def fetch_latency_matrix() -> list[netsim_pb2.LatencyEntry]:
    async with grpc.aio.insecure_channel(settings.netsim_grpc_target) as channel:
        stub = netsim_pb2_grpc.NetsimServiceStub(channel)
        response = await stub.GetLatencyMatrix(netsim_pb2.Empty())
        return list(response.entries)
