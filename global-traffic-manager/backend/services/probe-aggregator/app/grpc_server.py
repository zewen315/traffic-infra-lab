import grpc

from app.cache import cache
from app.gen import probe_aggregator_pb2, probe_aggregator_pb2_grpc


def _to_proto(entry) -> probe_aggregator_pb2.LatencyEntry:
    return probe_aggregator_pb2.LatencyEntry(
        prefix_cidr=entry.prefix_cidr, pop_id=entry.pop_id, latency_ms=entry.latency_ms
    )


class ProbeAggregatorServiceServicer(probe_aggregator_pb2_grpc.ProbeAggregatorServiceServicer):
    async def GetLatencyMatrix(self, request, context):
        return probe_aggregator_pb2.LatencyList(entries=[_to_proto(e) for e in cache.all_entries()])

    async def GetLatencyForPrefix(self, request, context):
        entries = cache.entries_for_prefix(request.prefix_cidr)
        if not entries:
            await context.abort(grpc.StatusCode.NOT_FOUND, f"Unknown prefix_cidr: {request.prefix_cidr}")
        return probe_aggregator_pb2.LatencyList(
            entries=[_to_proto(e) for e in sorted(entries, key=lambda e: e.latency_ms)]
        )


async def serve_grpc(port: int) -> grpc.aio.Server:
    server = grpc.aio.server()
    probe_aggregator_pb2_grpc.add_ProbeAggregatorServiceServicer_to_server(
        ProbeAggregatorServiceServicer(), server
    )
    server.add_insecure_port(f"0.0.0.0:{port}")
    await server.start()
    return server
