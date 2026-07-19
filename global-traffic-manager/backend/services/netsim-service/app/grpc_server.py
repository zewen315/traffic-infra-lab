import grpc

from app.gen import netsim_pb2, netsim_pb2_grpc
from app.state import state


class NetsimServiceServicer(netsim_pb2_grpc.NetsimServiceServicer):
    async def GetPops(self, request, context):
        return netsim_pb2.PopList(
            pops=[
                netsim_pb2.Pop(
                    pop_id=pop.pop_id,
                    region=pop.region,
                    ip_address=pop.ip_address,
                    max_rps=pop.max_rps,
                    health=state.health[pop.pop_id],
                )
                for pop in state.pops
            ]
        )

    async def GetAsns(self, request, context):
        return netsim_pb2.AsnList(
            asns=[netsim_pb2.Asn(asn=asn.asn, name=asn.name) for asn in state.asns]
        )

    async def GetPeering(self, request, context):
        return netsim_pb2.PeeringList(
            sessions=[
                netsim_pb2.PeeringSession(asn=session.asn, pop_id=session.pop_id, max_bps=session.max_bps)
                for session in state.peering
            ]
        )

    async def GetAsLinks(self, request, context):
        return netsim_pb2.AsLinkList(
            links=[netsim_pb2.AsLink(asn_a=link.asn_a, asn_b=link.asn_b) for link in state.as_links]
        )

    async def GetPrefixes(self, request, context):
        return netsim_pb2.PrefixList(
            prefixes=[netsim_pb2.Prefix(cidr=prefix.cidr, asn=prefix.asn) for prefix in state.prefixes]
        )

    async def GetLatencyMatrix(self, request, context):
        return netsim_pb2.LatencyList(
            entries=[
                netsim_pb2.LatencyEntry(
                    prefix_cidr=entry.prefix_cidr, pop_id=entry.pop_id, latency_ms=entry.latency_ms
                )
                for entry in state.latency
            ]
        )

    async def GetLatencyForPrefix(self, request, context):
        entries = [entry for entry in state.latency if entry.prefix_cidr == request.prefix_cidr]
        if not entries:
            await context.abort(grpc.StatusCode.NOT_FOUND, f"Unknown prefix_cidr: {request.prefix_cidr}")
        return netsim_pb2.LatencyList(
            entries=[
                netsim_pb2.LatencyEntry(
                    prefix_cidr=entry.prefix_cidr, pop_id=entry.pop_id, latency_ms=entry.latency_ms
                )
                for entry in sorted(entries, key=lambda e: e.latency_ms)
            ]
        )

    async def GetCurrentTraffic(self, request, context):
        return netsim_pb2.TrafficList(
            entries=[
                netsim_pb2.TrafficEntry(
                    prefix_cidr=prefix_cidr,
                    current_rps=rps,
                    peak_rps=peak_rps,
                    peak_hour_utc=peak_hour_utc,
                    overridden=overridden,
                )
                for prefix_cidr, rps, peak_rps, peak_hour_utc, overridden in state.current_traffic()
            ]
        )

    async def ApplyScenario(self, request, context):
        try:
            state.apply_scenario(
                action=request.action,
                pop_id=request.pop_id,
                status=request.status,
                prefix_cidr=request.prefix_cidr,
                override_rps=request.override_rps,
            )
        except ValueError as exc:
            await context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        return netsim_pb2.ScenarioResponse(status="applied")


async def serve_grpc(port: int) -> grpc.aio.Server:
    server = grpc.aio.server()
    netsim_pb2_grpc.add_NetsimServiceServicer_to_server(NetsimServiceServicer(), server)
    server.add_insecure_port(f"0.0.0.0:{port}")
    await server.start()
    return server
