# Setup and environment plan

> This is the preflight plan, not an instruction to install or modify the host now. Exact commands will be issued as a separate guided setup step after the documentation package is reviewed.

## 1. Intended project location

Create a sibling directory beside the old project:

`C:\Users\Dell\Documents\Programmes\Personal\scheme-project\BlvcEnterprise-Nexus`

Do not create Nexus inside the old `BlvcEnterprise` directory.

## 2. Known host environment (owner supplied)

- Windows 11, build reported as 10.0.26200.9974.
- Docker Desktop installed.
- WSL installed (owner reports WSL 3; verify exact `wsl --version` only if needed).
- Python 3.15.2 installed on host.
- Node.js 26.13.1 and npm 11.20.0 installed.
- PostgreSQL and pgAdmin 4 installed.
- Redis and Celery experience/tools available.
- Dell Precision 5530, 16 GB RAM, 512 GB physical storage with 312 GB partition available to the project.
- NVIDIA Quadro P1000, 4 GB VRAM; driver 555.99; `nvidia-smi` reported driver CUDA compatibility 12.5.

Do not assume local host PostgreSQL or Redis must be used. The initial app services are intended to run in a separate Docker Compose environment to isolate them from the old application.

## 3. Initial container baseline

- Python 3.14.x for application containers; host Python remains unchanged.
- PostgreSQL 18.x container, with current minor pinned.
- Redis container, pinned to a verified stable release.
- FastAPI API container and separate Celery worker/scheduler processes.
- React/Vite development container or host dev process as chosen after compatibility review.
- Optional Ollama CPU-only container, not required for core prediction operations.

## 4. Isolation checks before first startup

- Confirm the exact target directory.
- Confirm the old application remains untouched.
- Assign a unique Compose project name: `blvcenterprise-nexus`.
- Use unique service, network and volume names; avoid fixed `container_name` where possible.
- Select host ports that do not conflict with old application services.
- Use a separate `.env` and separate secrets.
- Never mount old PostgreSQL/Redis volumes or source folders.
- Do not use `docker system prune`, `docker volume prune` or broad destructive cleanup commands.

## 5. Host changes prohibited without explicit consent

No NVIDIA driver changes, CUDA installation, Windows upgrades, host Python replacement, Node/npm upgrade, PostgreSQL service changes or Redis service changes are required to start. Use containerized, pinned project dependencies where practical.

## 6. Version-lock policy

At setup, verify current stable versions and support matrices. Record exact versions in `pyproject.toml`/`uv.lock`, `package.json`/`package-lock.json`, Docker image tags/digests and this document's verified setup section. Do not use floating `latest` tags for reproducible build images.

## 7. Verified setup section

Stage 1 verified on 2026-12-06:

- Docker Compose project `blvcenterprise-nexus`.
- API, worker, web, PostgreSQL and Redis services running.
- Python 3.14, PostgreSQL 18 and Redis 8 container baselines with pinned digests.
- npm lock, Python lock and migration baseline present.
- Host ports remain localhost-bound.

The coding agent must add the actual commands, versions, ports, container names, health checks and test outcomes only after successful setup. Until then, treat this document as a plan.
