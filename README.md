# Infra Labs

> Learn distributed infrastructure by building the systems behind modern internet services.

Most engineers use infrastructure every day.

Few get the opportunity to build it.

This repository is a collection of hands-on infrastructure projects inspired by the internal platforms that power large-scale production systems. Instead of treating technologies like DNS, Kubernetes, service discovery, or traffic engineering as black boxes, each lab rebuilds the core ideas in a simplified but realistic way.

The goal is **not** to create production-ready software.

The goal is to understand **why these systems exist, how they work, and what trade-offs they make.**

---

## Philosophy

Infrastructure is what allows thousands of services to work together reliably.

Questions this repository aims to answer include:

* How does global traffic reach the nearest healthy region?
* How is traffic shifted during deployments?
* How are configuration changes distributed safely?
* How do large companies perform failover without downtime?
* How do services discover each other?
* Why are health checks more complicated than simply returning HTTP 200?
* Why do Kubernetes and service meshes exist?
* How do observability systems collect and aggregate millions of metrics?

Reading architecture diagrams explains *what* these systems do.

Building them explains *why* they were designed this way.

---

## Projects

### Global Traffic Manager (GTM)

A simplified global traffic management system inspired by production traffic engineering platforms.

Topics include:

* Traffic map generation
* Latency-aware routing
* Capacity-aware routing
* Health aggregation
* DNS map publishing
* Regional failover
* Progressive traffic shifting
* Configuration versioning and rollback

Future projects will expand the repository into other areas of modern infrastructure.

Planned labs include:

* Kubernetes Scheduler
* Configuration Distribution System
* Service Discovery
* Distributed Health Checking
* Observability Platform
* Metrics Aggregation
* Log Pipeline
* Disaster Recovery Simulator
* Deployment Controller
* Service Mesh Fundamentals

---

## Design Principles

Every project follows the same philosophy:

* Build from first principles.
* Keep the implementation understandable.
* Simulate real production scenarios.
* Visualize failures whenever possible.
* Favor learning over feature completeness.

Most projects are intentionally much smaller than their real-world counterparts, while preserving the architectural ideas that make them interesting.

---

## Running the Labs

Each lab is self-contained and includes its own documentation.

Most labs can be started locally using Docker Compose:

```bash
cd projects/<lab-name>
docker compose up
```

Some experiments intentionally require multiple processes or containers to simulate distributed systems, but every project is designed to run on a single development machine.

---

## Relationship to System Design Labs

This repository focuses on **infrastructure**.

If you're interested in building applications such as Twitter, YouTube, Dropbox, or URL Shorteners, check out the companion project:

**System Design Labs**

Together they answer two complementary questions:

* **System Design Labs** — How are internet applications built?
* **Infra Labs** — What infrastructure makes those applications possible?

---

## License

MIT
