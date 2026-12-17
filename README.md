# BHAVY X NIK · Control plane

A modular foundation for a secure bot-hosting panel. This repository currently delivers **Milestone 1 (working foundation)**: the responsive React control-plane shell, a FastAPI API, first-owner setup, session authentication, role checks, audit events, an initial database schema, and live measurements from the panel host.

> **Honest scope:** This is not yet a production bot-hosting service. No container runtime is connected, so the panel deliberately cannot create/start/stop user workloads. File management, live console, package operations, Gemini tools, backups, schedules, notifications, and server-specific metrics are not implemented. Those sections are visibly marked unavailable in the UI rather than simulated.

## What works now

- **Owner setup and sign-in** — one-time first-run setup, Argon2id password hashing, deployment-time bootstrap support, login throttling, secure session cookies, expiry/revocation, CSRF checks on authentication and state-changing requests, and a forced password change for an owner bootstrapped from environment variables.
- **Role controls** — `owner`, `admin`, and `user`; admins cannot grant themselves or other users admin access; the owner cannot be suspended or deleted; destructive account actions require confirmation and are audited.
- **Account administration** — owner/admin can create users, suspend/restore them, and review accounts. The owner is protected. An account with server records cannot be deleted until those records are transferred or removed.
- **Live control-plane health** — database connectivity, truthful server inventory counts, CPU/memory/disk/network counters from `psutil`, host uptime, API process memory, and recent audit events. Host metrics are explicitly labelled and are **not** server-container metrics. The short resource history lives in API memory and resets when that process restarts.
- **Panel UI** — responsive dark/light themes, mobile navigation, setup/sign-in screens, overview, server inventory, resource monitor, audit trail, account settings, and owner/admin control center. Unimplemented modules are disabled rather than represented as working features.
- **Persistence and migrations** — SQLAlchemy models, an Alembic initial migration, SQLite for local development, and PostgreSQL in the Compose deployment.

## Stack and layout

- `frontend/` — React + TypeScript + Tailwind CSS, Framer Motion, Lucide icons, Vite.
- `backend/app/` — FastAPI, SQLAlchemy, Argon2id auth, role/CSRF dependencies, monitoring and audit services.
- `backend/migrations/` — Alembic migration environment and initial schema.
- `backend/tests/` — API and security tests.
- `deploy/nginx.conf`, `Dockerfile`, `docker-compose.yml` — container build and reverse-proxy deployment.

## Local development

Requirements: Node.js 20+, Python 3.11+, npm, and (for production deployment) Docker Compose.

```bash
npm install
npm run build

python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Run the API in terminal 1:

```bash
APP_ENV=development \
AUTO_CREATE_SCHEMA=true \
DATABASE_URL=sqlite:///./data/bhavynik.db \
DATA_DIR=./data \
python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload
```

Run the Vite UI in terminal 2:

```bash
npm run dev
```

Open the Vite address shown in the terminal. The dev server proxies `/api` to the API on port `8000`. On an empty **development** database the one-time owner setup form is open; choose a username and a unique password of at least 12 characters. Production setup is locked unless configured as described below. No default owner password is embedded in source. For an HTTPS preview embedded as a cross-site iframe, use `COOKIE_SECURE=true COOKIE_SAMESITE=none` for that preview process so the browser can send its session cookie; do not weaken the production default (`Secure` + `SameSite=Lax`).

SQLite stores its local data under `./data/`, which is ignored by Git. To use PostgreSQL locally, set `DATABASE_URL=postgresql+psycopg://...` and run migrations as described below.

## Tests and checks

```bash
.venv/bin/python -m pytest -q backend/tests
npm run build
```

The backend tests cover one-time setup, setup-token enforcement, protected-owner rules, CSRF rejection, session revocation after password change, role-aware user management, forced password change for an environment-bootstrapped owner, and database-backed dashboard responses.

## Production deployment (Docker Compose)

The provided Compose stack uses PostgreSQL, an unprivileged API container and an Nginx forwarding container. The API port is not published directly. The Nginx port binds to loopback by default so a host-level TLS reverse proxy can be placed in front of it.

1. On a compatible Ubuntu VPS, install Docker Engine and the Compose plugin. Confirm your provider permits Docker, persistent volumes, a reverse proxy, and background containers.
2. Configure environment values:

   ```bash
   cp .env.example .env
   python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
   ```

   Put the generated value in `OWNER_SETUP_TOKEN`. Also replace the PostgreSQL password with a long random value, and use the same URL-safe value in `DATABASE_URL`. Keep `.env` private (`chmod 600 .env`) and never commit it. `INITIAL_OWNER_USERNAME` and `INITIAL_OWNER_PASSWORD` can instead bootstrap the first owner; set both only at deployment time. Such an account must change its password after its first sign-in. Do not put those values in the image, frontend, logs, or repository.
3. Start the stack:

   ```bash
   docker compose up -d --build
   docker compose ps
   docker compose logs --tail=100 api
   ```

   The API applies Alembic migrations before it starts. The panel's HTTP listener defaults to `127.0.0.1:8080` on the host; change `PANEL_HTTP_PORT` if necessary. Do not expose the API container's internal port.
4. Put a host-level Nginx, Caddy, or equivalent TLS reverse proxy in front of `http://127.0.0.1:8080`. Configure DNS to point your domain at the VPS, obtain/renew a Let's Encrypt certificate using your chosen proxy's supported workflow, and forward the original `Host`, `X-Real-IP`, `X-Forwarded-For`, and `X-Forwarded-Proto: https` headers. `deploy/nginx.conf` preserves the forwarded scheme from this trusted loopback-only front proxy and adds a rate limit to login/setup. The in-memory API limiter is process-local; keep the panel behind a trusted proxy and add provider/edge rate limits for multi-process deployments. The included Nginx container is **HTTP only**; HTTPS/certificate issuance is not automatic.
5. Visit the HTTPS domain. If using token-based setup, enter the value from `OWNER_SETUP_TOKEN` in the first-run form. After owner setup, remove that token from `.env` and restart the API if you do not need it for future recovery; the database blocks subsequent setup attempts once an account exists.

### Deployment notes

- Set `APP_ENV=production` and keep `COOKIE_SECURE=true`. Do not use production credentials over plain HTTP: browsers will not send the secure session cookie without HTTPS.
- Production schema creation is disabled; Compose runs `alembic upgrade head`. For manual deployments, run `alembic upgrade head` from the repository root with `DATABASE_URL` set before starting Uvicorn.
- Back up the PostgreSQL volume and the deployment configuration separately. The current app does not implement in-panel backup/restore.
- The `api` container drops Linux capabilities, runs as a non-root user, is read-only except for its data volume and `/tmp`, and has no Docker socket mounted. This is intentional: ordinary panel users cannot obtain host-shell or Docker access.
- Docker/container runtime integration is not implemented yet. Do not add `/var/run/docker.sock` or claim workload isolation is enabled. A future hosting milestone should use a narrowly privileged runtime service with per-workload CPU, memory, storage, network and filesystem boundaries.
- Docker Compose's resource limits and provider networking capabilities vary by platform. Verify your VPS's memory, disk, firewall, public port allocations, and backup policy; only expose the TLS proxy's public ports.

## API outline

All routes are same-origin under `/api`:

- `GET /health` — public liveness/database/runtime capability summary.
- `GET /auth/status` — first-run status and a short-lived pre-auth CSRF cookie.
- `POST /auth/setup`, `POST /auth/login`, `GET /auth/me`, `POST /auth/logout`, `POST /auth/change-password`.
- `GET /dashboard`, `GET /servers`, `GET /system/metrics`, `GET /activity` — authenticated, permission-scoped panel data.
- `GET /admin/users`, `POST /admin/users`, `PATCH /admin/users/{id}/status`, `DELETE /admin/users/{id}` — administrative account management.
- Development-only OpenAPI docs: `/api/docs`.

## Milestones still required for the full brief

1. **Hosting core:** runtime adapter, safe container provisioning, lifecycle controls, container-scoped logs/console, per-server resource metrics and WebSockets.
2. **Files and runtimes:** path-confined file service, safe uploads/archive extraction, editor, startup configuration, environment secrets and package operations.
3. **Gemini assistant:** server-side API credentials, permission-checked tool registry, explicit approvals/diffs, redaction, tool audit trail and comprehensive tool tests. No Gemini connection or 60-tool registry exists yet.
4. **Reliability and admin:** isolated backups/restore, schedules, notifications, security-event workflow, retention policies and additional system health checks.
5. **Production hardening:** independent security review, load/rate-limit testing, operational backup/restore rehearsal, HTTPS deployment validation, and provider-specific runtime tests.
