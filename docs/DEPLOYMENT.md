# Deployment

The portal is a FastAPI application with static templates and file-backed
instance data. There is no database and no write path at runtime.

## Local

```bash
pip install -e ".[dev]"
./scripts/run_portal.sh
# http://127.0.0.1:8794/
```

Set `HOST=0.0.0.0` and `PORT=8000` to expose it on a network interface.

## Docker

The image contains the application and catalog. Instance data is mounted
read-only so the image stays small and datasets can be updated independently.

```bash
docker compose up --build
# http://127.0.0.1:8000/
```

Production compose should put the service behind a reverse proxy with TLS and
cache the static assets. The health endpoint is `/api/health`; the QA report is
`/api/qa`.

## systemd

```ini
[Unit]
Description=BC Open Wood Supply Portal
After=network.target

[Service]
User=portal
WorkingDirectory=/opt/fresh-tsa-portal
Environment=HOST=127.0.0.1
Environment=PORT=8794
ExecStart=/opt/fresh-tsa-portal/.venv/bin/python -m uvicorn portal.app:app --host ${HOST} --port ${PORT}
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Put nginx or Caddy in front for TLS. The app trusts proxy headers only when the
ASGI server is configured to do so; see the uvicorn `--proxy-headers` option.

## Data packaging

Instances are file-backed and can be large (about 600 MB for all 37 TSAs).
Build a release artifact with checksums:

```bash
python scripts/package_instances.py
# dist/instances-YYYYMMDD.tar.gz
# dist/instances-YYYYMMDD.manifest.json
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
