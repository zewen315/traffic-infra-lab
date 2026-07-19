# Design Tradeoffs

See [README.md](./README.md) for the project overview and current status. This is a running log of the non-obvious decisions behind GTM's design, in the order they came up - not a polished spec.

### A simulated BGP peering fabric, not a flat region-latency matrix

The first version of netsim modeled "routing" as a flat region-to-region cost matrix (`us-east <-> eu-west = 80ms`) with prefixes tagged by a raw `region_hint`. That's not how the internet actually works, and it made the "routing" signal indistinguishable from "latency" - just two names for the same number. It was replaced with an actual AS-level model: ASNs, which PoP(s) each one peers with directly (`peering.txt`), and which ASNs are adjacent to each other (`as_links.txt`). A prefix's reachability to a given PoP is now a real graph question (aspath length via peering/adjacency), and latency is a separate, explicitly-measured signal (`latency.txt`) - the two can and do disagree (e.g. an ASN with a short aspath to a PoP isn't necessarily the lowest-latency one).

### ASN adjacency doesn't distinguish peering from transit

Early iterations split ASN-to-ASN links into settlement-free peering (`as_links.txt`) versus paid customer-transit (`transit.txt`), mirroring real BGP relationship types. This was collapsed into one file. As the network operator, we only reliably know two things: which ASNs peer with *us* directly (that's our own BGP config - `peering.txt`), and which ASNs are adjacent to which others in the AS-path sense (observable from the AS-path attribute on routes we receive). The commercial nature of a third-party link isn't something we can see, so the model doesn't pretend to know it - `as_links.txt` is pure adjacency, undirected, used only for aspath-length computation.

### AS9: a catch-all backbone, for redundancy, not just realism

Without a universal fallback, an ASN with a single upstream (e.g. AS106, originally only reachable via AS105 -> AS103 -> sin) goes fully unreachable if that one upstream fails - a single point of failure that doesn't reflect how real multi-homed networks operate. AS9 peers with us at all 4 PoPs and is a second adjacency for every other ASN, so any single peering session or regional peer failing still leaves every prefix a path. A direct/shorter path is still preferred when available (lower aspath); AS9 only matters once something else breaks.

### Peering-link capacity is bits/sec; PoP capacity is requests/sec

These are different physical resources and shouldn't share a unit. A PoP's `max_rps` (`pops.txt`) is its application-serving capacity (compute/termination). A peering session's `max_bps` (`peering.txt`) is the physical port bandwidth on the link itself - the thing that actually saturates and forces traffic onto a longer path (e.g. AS101's deliberately narrow 1 Gbps session at lga, next to AS100's 10 Gbps, so it's easy to demo overflowing onto AS100/AS9). Converting a prefix's demand (rps) into bits/sec on a specific link needs an avg-response-size assumption - deferred to whichever service actually does that attribution (allocator), not fixtured now.

### PoP routing tables are computed, not fixtured

An earlier version of `routes.txt` was a static fixture: each PoP's routing table, built by collapsing each ASN's fine-grained prefixes into minimal covering CIDR aggregates (mirroring how a real ISP announces one aggregate instead of a route per customer sub-block), used for a longest-prefix-match lookup. This computation - aggregate + LPM over the peering/adjacency graph - is exactly what candidates-builder's job is, so it was pulled out of the fixtures entirely. netsim-service exposes only the raw graph (ASNs, peering, adjacency); nothing downstream reads a precomputed routing table.

### netsim-service is the single source of truth - nothing reads its fixture files directly

The `.txt` files under `netsim-service/fixtures/` are its own startup seed data, not a shared data layer. Every other service (probe-aggregator, routing-collector, health-monitor, load-provider, capacity-provider, and transitively everything downstream) gets its data by calling netsim-service's API, never by reading those files. This keeps netsim-service's live, mutable state (health, capacity drift, scenario injection) as the single place "the current state of the simulated network" can change, and makes it possible to point the whole pipeline at a different signal source later without touching any other service.

### Capacity is a derived signal, not three separate filters

A PoP or link's *usable* capacity depends on three things: its static ceiling (`pops.txt`/`peering.txt`), its live health (healthy/degraded/down, from health-monitor), and any manual drain. Rather than having allocator apply three independent filters, capacity-provider combines all three into one effective-capacity number that allocator consumes directly - a down or drained resource simply reports zero usable capacity. Drains specifically are a config file consumed by capacity-provider (not their own service, not a table allocator owns), since a drain's only effect is "this resource's usable capacity is now zero" - exactly capacity-provider's domain.

### Traffic demand is computed live from a peak value, not stored/drifted state

Every other piece of live netsim state (PoP health, capacity) is mutable and drifts or changes via explicit scenario injection. Per-prefix traffic demand is different: it needs a smooth, predictable daily curve (peak in the evening, trough ~10% of peak 12 hours later), which is far easier to get right as a pure function of time than as a background task nudging a stored number. Each prefix gets a `peak_rps` and a `peak_hour_utc` (`traffic.txt`); current demand is `peak_rps * fraction_of_peak(now_utc.hour)`, evaluated on request rather than persisted.

### load-provider stays stateless; allocator does the attribution

A pop or link's *current load* only exists once something has decided which pop serves which prefix - and that decision is allocator's own output, not an independent fact netsim can simulate. Rather than closing that loop with a separate service that needs to know the current map to compute load (a real circular dependency), load-provider only ever reports each prefix's ground-truth demand in isolation. Allocator does the bin-packing itself: walking candidates for each prefix, it tracks how much of each pop's capacity-provider-reported headroom it has already committed within its own pass, checking remaining headroom against load-provider's per-prefix number as it goes.

### Publisher fans out to dns-server and map-service separately

Allocator's decision has two different consumers with different needs: dns-server needs it in DNS/zone form to answer real queries (including EDNS Client Subnet), map-service needs it as a queryable HTTP API ("what pop is prefix X mapped to") for the dashboard and debugging. Rather than allocator (or map-service) pushing to DNS directly, publisher is the single fan-out point that takes one decision and distributes it to both - so a slow/failing DNS push doesn't block the map API from reflecting the latest decision, and vice versa.

### Progressive/weighted traffic shifting is deferred to v2

v1 is a hard cutover: each prefix maps to exactly one PoP at a time, one DNS answer. Weighted/gradual shifting (10% -> 50% -> 100%) would need multi-candidate DNS answers and stable-hash client selection - real added surface across allocator, publisher, and dns-server, for a scenario that overlaps heavily with what map versioning and regional failover already demonstrate. Noted explicitly rather than silently dropped, since it was originally listed as a GTM topic.

### Unary RPC everywhere, not streaming

Streaming's real justification is payload size - a single response too large or slow to buffer whole - not "the data changes over time." Nothing in GTM is big enough to need chunking (health status, capacity numbers, candidate lists are all small, structured, and current-snapshot-sized), so every service-to-service call is unary, including health-monitor -> capacity-provider, which might otherwise look like a natural fit for a long-lived push stream. gRPC's streaming primitives aren't used anywhere in v1.

### gRPC internally, REST at the edges

Internal service-to-service calls (candidates-builder <-> allocator, capacity-provider <-> allocator, etc.) use unary gRPC deliberately, as practice with protobuf schemas and codegen rather than because GTM needs gRPC's performance characteristics. Anything a browser talks to directly (map-service's dashboard API, netsim-service's control-panel API) stays REST/JSON through the nginx gateway, since raw gRPC isn't browser-friendly without a grpc-web proxy layer - a real chunk of infra most systems only add when they actually need it. This mirrors the common real-world split: gRPC mesh internally, REST/JSON at the public edge.

### Prometheus (pull) for trends, not a push-based metrics store

Trend/time-series data (PoP load over the last hour, capacity utilization, health flap history) doesn't belong in map-service's DB (it's not decision state) and shouldn't be re-fetched fresh on every dashboard render (that loses history). Every service exposes a `/metrics` endpoint; Prometheus scrapes them on an interval and stores the time series; Grafana queries Prometheus for the actual dashboards/panels. This is deliberately the pull model (Prometheus scrapes) rather than a push model (services send counters to a collector, the ODS pattern) - a real architectural choice, not just a naming difference: pull means the collector owns discovery and services just need to expose current state, which is why it pairs naturally with service discovery.

Real Prometheus + Grafana are used as-is rather than hand-built, on the same reasoning as using real Postgres/Redis/MinIO in the twitter lab: infra-labs' "rebuild the core ideas" philosophy applies to what a given lab is actually *about* (traffic management/DNS here), not to supporting infrastructure. An ad-hoc DB-exploration layer over map-service's Postgres (Scuba-equivalent - likely Metabase or Superset) is deferred until map-service actually has data worth exploring.

### Two dashboards, not one

The frontend has two distinct products: a netsim control dashboard (view simulated network state, inject conditions - fail a PoP, saturate a link, shift traffic) and the GTM operational dashboard (current map, per-pop usage, drains, debug/candidate trace). They're kept visually and structurally separate - "reality changed" (netsim) and "operator override" (drains, in GTM's own dashboard) are different levers and shouldn't be presented as the same kind of action.
