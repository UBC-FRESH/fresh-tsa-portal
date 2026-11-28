# Deployment

The portal is a FastAPI application with static templates and file-backed
instance data. There is no database and no write path at runtime.

The consistent 37-instance bundle is the DataLad dataset at
`../tsa-instances-consistent`. Point the portal at it with
`TSA_INSTANCES_ROOT`; the repository's `instances/` preserves the original
archive instances.

## Local

```bash
pip install -e ".[dev]"
./scripts/run_portal.sh
# http://127.0.0.1:8794/
```

Bind a network interface with:

```bash
HOST=0.0.0.0 PORT=8000 ./scripts/run_portal.sh
```

On a clean host that exposes the portal on all IPv4 interfaces. In the shared
development container, port 8000 is already bound by JupyterHub, so the verified
deployment uses port 8080:

```bash
HOST=0.0.0.0 PORT=8080 ./scripts/run_portal.sh
```

Smoke-test any deployment with:

```bash
./scripts/check_deployment.sh http://10.232.253.210:8080
```

```text
OK   /api/health (HTTP 200, contains "full_count":37)
OK   /api/qa (HTTP 200, contains "optimized":37)
OK   /qa (HTTP 200, contains Instance metrics)
OK   /tsa/tsa-22 (HTTP 200, contains Okanagan)
OK   /   (HTTP 200, contains All 37 TSAs)
```

The uvicorn access log confirms requests arrive from the non-loopback address:

```text
INFO:     Uvicorn running on http://0.0.0.0:8080 (Press CTRL+C to quit)
INFO:     10.232.253.210:49612 - "GET /api/health HTTP/1.1" 200 OK
INFO:     10.232.253.210:49616 - "GET /qa HTTP/1.1" 200 OK
INFO:     10.232.253.210:49618 - "GET /tsa/tsa-22 HTTP/1.1" 200 OK
```

## Docker

The image contains the application and catalog. Instance data is mounted
read-only so the image stays small and datasets can be updated independently.

```bash
docker compose up --build
# http://127.0.0.1:8000/
```

The compose file mounts `../tsa-instances-consistent` read-only and sets
`TSA_INSTANCES_ROOT` inside the container.

Production compose should put the service behind a reverse proxy with TLS and
cache the static assets. The health endpoint is `/api/health`; the QA report is
`/api/qa`.

## systemd

A hardened unit is provided at `deploy/fresh-tsa-portal.service`. It binds
`0.0.0.0:8080`, runs as an unprivileged user, and keeps the instance tree
read-only:

```bash
sudo useradd --system --home /opt/fresh-tsa-portal --shell /usr/sbin/nologin portal
sudo cp deploy/fresh-tsa-portal.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now fresh-tsa-portal
sudo systemctl status fresh-tsa-portal
```

Change `Environment=PORT=` in the unit if 8080 is not free. Put nginx or Caddy in
front for TLS (`deploy/nginx.conf` is a starting point). The unit passes
`--proxy-headers` so client addresses survive the reverse proxy.

## Data packaging

Instances are file-backed and can be large (about 1.3 GB for all 37 TSAs).
Build a release artifact with checksums:

```bash
TSA_INSTANCES_ROOT=/srv/shared-data/gep/ws4/tsa-instances-consistent \
  python scripts/package_instances.py --out dist/instances-consistent-YYYYMMDD.tar.gz
# dist/instances-consistent-YYYYMMDD.tar.gz
# dist/instances-consistent-YYYYMMDD.tar.manifest.json
```

Unpack it at the repository root before starting the service. The archive
contains `instances/tsa-*/` only; `full-builds/` is not needed at runtime.

## Runtime checks

```bash
curl -fsS http://127.0.0.1:8000/api/health
curl -fsS http://127.0.0.1:8000/api/qa | python -m json.tool | head
```

The `/qa` page renders the same report for humans.

## Updating an instance

1. Build or import the dataset under `full-builds/<slug>/`.
2. Run `python scripts/promote_thlb_optimized_batch.py --only <slug>`.
3. Run `python scripts/verify.py` and `python scripts/qa_report.py`.
4. Restart the service (templates and instance JSON are read per request, but a
   restart is the simplest way to guarantee a clean process state).
