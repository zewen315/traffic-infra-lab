# Kubernetes Usage Lab

> Hands-on practice with Kubernetes itself — not implementing it (see `../impl/`), just driving it: deployments, services, scaling, probes, rollouts, and failure injection on a real (if tiny) multi-node cluster.

## What's Here

Two intentionally trivial HTTP services wired together through a queue, so there's real service-to-service traffic to observe:

- **`api`** — `POST /tasks` pushes a task ID onto a Redis list; `GET /health`, `GET /`.
- **`worker`** — background thread `BLPOP`s tasks off the same list and "processes" them (random sleep); `GET /health`, `GET /status` reports how many tasks *that pod* has handled.
- **`redis`** — the queue connecting them.

Each response includes the pod's own hostname, so you can visibly watch the Service load-balance across replicas instead of taking it on faith.

```text
usage/
├── kind-config.yaml         # 1 control-plane + 2 worker nodes
├── manifests/
│   ├── namespace.yaml
│   ├── redis.yaml
│   ├── api.yaml               # Deployment (2 replicas) + Service
│   └── worker.yaml              # Deployment (3 replicas) + Service
└── services/
    ├── api/                      # Flask + redis-py
    └── worker/                     # Flask + redis-py
```

## Prerequisites

```bash
brew install kind kubectl
```

Docker must be running — `kind` runs cluster nodes as Docker containers.

## 1. Create the Cluster

```bash
cd infra-labs/kubernetes/usage
kind create cluster --config kind-config.yaml
kubectl get nodes -o wide     # should show 1 control-plane + 2 workers
```

## 2. Build & Load the Images

`kind` clusters can't pull from your local Docker daemon directly — images have to be built, then explicitly loaded into the cluster's nodes.

```bash
docker build -t usage-api:local ./services/api
docker build -t usage-worker:local ./services/worker

kind load docker-image usage-api:local --name usage-lab
kind load docker-image usage-worker:local --name usage-lab
```

## 3. Deploy

```bash
kubectl apply -f manifests/
kubectl get pods -n usage-lab -o wide     # watch them get scheduled across the 2 worker nodes
```

## 4. Drive Some Traffic

```bash
kubectl -n usage-lab port-forward svc/api 8080:80
```

In another terminal:

```bash
for i in $(seq 1 20); do curl -s -X POST localhost:8080/tasks; echo; done
```

Then check who did the work:

```bash
kubectl -n usage-lab port-forward svc/worker 8081:80
curl -s localhost:8081/status   # run repeatedly — the Service round-robins you across the 3 worker pods
```

## Exercises

Roughly in order of how much they'll teach you. Each maps to a topic in `system-design-patterns/kubernetes/`.

1. **Service load balancing** — hit `worker`'s `/status` repeatedly via the Service and confirm requests spread across pods (`kubectl get pods -o wide` to see which pod answered by hostname).
2. **Scaling** — `kubectl scale deployment worker -n usage-lab --replicas=6`, then re-run the traffic loop and watch throughput/distribution change. Scale back down and watch pods terminate.
3. **Self-healing** — `kubectl delete pod <one-worker-pod> -n usage-lab` mid-traffic. Confirm the Deployment controller replaces it and the queue keeps draining without you doing anything.
4. **Rolling updates** — change the `sleep` range in `worker/app.py`, rebuild, reload the image, `kubectl rollout restart deployment/worker -n usage-lab`, and watch `kubectl rollout status` — zero dropped tasks if probes are configured right.
5. **Bad rollout / rollback** — deliberately break `worker/app.py` (e.g. crash on startup), rebuild/reload, roll it out, watch it fail `CrashLoopBackOff`, then `kubectl rollout undo deployment/worker -n usage-lab`.
6. **Probes matter** — temporarily make `/health` always return 500. Watch what happens to a rolling update (new pods never go Ready, rollout stalls) vs. what happens with no readiness probe at all (traffic gets sent to broken pods immediately).
7. **Resource limits** — lower `worker`'s memory limit until it gets `OOMKilled` under load; find the evidence (`kubectl describe pod`, exit code 137).
8. **Node-level failure** — `docker stop usage-lab-worker2` (kills a kind node's container) and watch how long it takes Kubernetes to notice and reschedule that node's pods elsewhere.
9. **Autoscaling** — install `metrics-server` (needs a couple of kind-specific flags to tolerate the fake kubelet certs), add an `HorizontalPodAutoscaler` for `worker` on CPU, and generate enough load to trigger a scale-up.
10. **Config without a rebuild** — move `REDIS_ADDR` into a `ConfigMap`, mount it as an env var, and change it without touching the image.

## Teardown

```bash
kind delete cluster --name usage-lab
```
