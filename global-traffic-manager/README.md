# Global Traffic Manager (GTM)

A simplified, hands-on rebuild of a DNS-based global traffic management system - the kind of infrastructure that decides which edge PoP a client's DNS query should resolve to, based on latency, network topology, capacity, and health.

GTM ingests network signals (latency, BGP-style routing/peering, capacity, health, manual drains), computes a map of client network prefix -> edge PoP, publishes that map as DNS records to a custom authoritative DNS server, and exposes a dashboard for watching per-PoP usage and debugging *why* a given prefix resolved where it did.

All signal data is synthetic for now - generated and served by a purpose-built network simulator (`netsim-service`) rather than pulled from anything real.

## Status

Design is settled through the full pipeline below; implementation has only reached netsim-service's data model (fixtures) so far. `netsim-service/app/*.py` still reflects an earlier, simpler design and needs a rewrite to match the ASN/peering model described here before any other service can be built against it. Everything past netsim-service is designed but not yet scaffolded. Being built one service at a time.

## Architecture

```
netsim-service (source of truth: all fixtures loaded as live, mutable state; API-only access)
  |
  |- probe-aggregator -----------.
  |- routing-collector ----------+--> candidates-builder --.
  |                              |                          |
  |- health-monitor --> capacity-provider ------------------+--> allocator --> publisher --+--> dns-server
  |        (+ drains.txt config file, consumed here) -------'                              |
  |                                                                                          |
  '- load-provider ----------------------------------------------------------------------- '--> map-service
```

| Service | Role |
|---|---|
| `netsim-service` | Synthetic network signal source. Loads its fixtures as live, mutable state at startup; everything else reads it via API, never the files directly. Owns capacity drift, health/scenario injection, and the per-prefix traffic demand curve. |
| `probe-aggregator` | Wraps netsim's measured latency (`latency.txt`) for candidates-builder. |
| `routing-collector` | Wraps netsim's AS-level graph - ASNs, direct peering sessions, AS-to-AS adjacency. |
| `candidates-builder` | Combines routing-collector's graph with probe-aggregator's latency into a ranked list of viable candidate PoPs per prefix (aspath + latency, before any capacity/health filtering). |
| `health-monitor` | Live health status (healthy/degraded/down) per PoP and peering link. |
| `capacity-provider` | Combines each PoP/link's static capacity ceiling with health-monitor's status and manual drains (`drains.txt`) into one effective, usable-capacity number. |
| `load-provider` | Each prefix's current traffic demand (ground truth, not attributed to any PoP - see TRADEOFFS.md). |
| `allocator` | The decision engine: walks candidates-builder's ranked list per prefix, filtered by capacity-provider's headroom and load-provider's demand, and picks a winner. Does its own bin-packing across a single computation pass. |
| `publisher` | Fans allocator's decision out to dns-server and map-service. |
| `dns-server` | Custom authoritative DNS server (dnslib), answers real queries honoring EDNS Client Subnet. |
| `map-service` | Queryable HTTP API for the current prefix -> PoP map (what the dashboard and debug tools read). |

Internal service-to-service calls (everything above except what a browser talks to directly) use unary gRPC. map-service's dashboard API and netsim-service's control-panel API stay REST/JSON through the nginx gateway, since browsers can't easily speak raw gRPC. Nothing in the pipeline uses streaming RPC - every payload here is small/current-snapshot-sized, and streaming's real justification is payload size, not "the data changes over time."

Every service also exposes a `/metrics` endpoint; Prometheus scrapes them and Grafana provides the trend dashboards (PoP load over time, capacity utilization, health flap history) - a pull-based metrics pipeline, separate from map-service's own DB-backed current-state API and from dashboards that just pull live data with no persistence. See TRADEOFFS.md for why those three patterns are split the way they are.

Frontend is two separate dashboards: a netsim control panel (view + mutate simulated network conditions) and the GTM operational dashboard (map, per-PoP usage, drains, debug/candidate trace).

See [TRADEOFFS.md](./TRADEOFFS.md) for the reasoning behind each of these decisions.

## Simulated network

netsim-service's fixtures (`backend/services/netsim-service/fixtures/`) define the initial state of a small synthetic internet:

- **`pops.txt`** - 4 edge PoPs, named by IATA metro code: `sea` (us-west), `lga` (us-east), `lhr` (eu), `sin` (apac). Each has a serving capacity in `max_rps`.
- **`asns.txt`** - client-side networks: 4 that peer with us directly (AS100, AS101, AS102, AS103), 2 one hop further out via transit (AS104, AS105), 1 two hops out (AS106), and AS9, a catch-all backbone peering at all 4 PoPs so no single link failing strands anyone.
- **`peering.txt`** - which ASN peers with us at which PoP, and that session's bandwidth (`max_bps`).
- **`as_links.txt`** - AS-to-AS adjacency (undirected), used to compute aspath length for ASNs without direct peering.
- **`prefixes.txt`** - 30 client IP prefixes (RFC 5737 documentation ranges, safe for local `dig`/ECS testing), 5 per user-bearing ASN, grouped by region into separate blocks mirroring real RIR allocation.
- **`latency.txt`** - measured latency for every (prefix, PoP) pair - explicit data, not derived from a formula.
- **`traffic.txt`** - each prefix's peak demand (`peak_rps`) and the UTC hour its local peak occurs, for the live diurnal traffic curve.

## Running the lab

Not yet runnable end-to-end - see Status above.
