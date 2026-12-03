# Dockerize

Only when there's no working Docker setup. If one exists, use it and fix only what's broken.

## What to add

- `Dockerfile` per service, **multi-stage**: `deps` (install from the lockfile) → `build` → `runtime` (slim base, non-root user, only built output + prod deps).
- `compose.yaml` at the root:
  - app services
  - DB / cache with named volumes and `healthcheck`
  - `depends_on: condition: service_healthy`
  - a one-shot `migrate` (and `seed`) service
  - ports bound to `127.0.0.1` for dev
  - `env_file: .env`
- `.dockerignore`: `node_modules`, `.git`, build output, `.env*` (but not `.env.example`), logs, media.
- `.env.example` with **placeholders only** (`<openssl rand -hex 32>`), never sample real-looking keys.
- A `/health` (or equivalent) endpoint if the app has none, used by the healthcheck.
- README section: `docker compose up -d --build`, migrate, seed, URLs.

## Base images (pin a major, prefer slim/alpine where native deps allow)

| Stack | Build → runtime |
|---|---|
| Node (API) | `node:22-slim` → `node:22-slim`, `npm ci --omit=dev`, `USER node` |
| Next.js | `output: 'standalone'`, copy `.next/standalone` + `.next/static` + `public` |
| Vite/static SPA | `node:22-slim` build → `nginx:alpine` serving `dist/` with SPA fallback |
| Python | `python:3.12-slim`, `pip install --no-cache-dir`, gunicorn/uvicorn |
| PHP/Laravel | `composer:2` deps → `php:8.3-fpm-alpine` + nginx, `artisan config:cache` |
| Go | `golang:1.23` → `gcr.io/distroless/static` |

Monorepos: build from the repo root context and install only the needed workspace (`npm ci -w <pkg> --include-workspace-root`).

## Verify

1. `docker compose build` is clean.
2. `docker compose up -d`; every service is `healthy`.
3. Run the migration, then the seed.
4. Hit the app in the browser and run its checks inside a container.

Files created by root inside containers (e.g. `.next`) can't be deleted from the host. Remove them from a container: `docker run --rm -v "$PWD:/r" alpine rm -rf /r/<dir>`.
