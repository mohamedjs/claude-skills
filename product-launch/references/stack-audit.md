# Stack audit

## 1. Identify the stack (read, don't guess)

| Look at | Tells you |
|---|---|
| `package.json` (+ workspaces), `pnpm-workspace.yaml`, `turbo.json`, `nx.json` | JS/TS, monorepo layout, framework (next, nuxt, vite, express, fastify, nest, remix, astro, expo, electron) |
| `composer.json`, `artisan` | PHP / Laravel / Symfony |
| `pyproject.toml`, `requirements*.txt`, `manage.py` | Python / Django / FastAPI / Flask |
| `go.mod`, `Cargo.toml`, `pom.xml`, `build.gradle*`, `*.csproj`, `Gemfile`, `pubspec.yaml` | Go, Rust, Java/Kotlin (Spring), .NET, Rails, Flutter |
| `Dockerfile*`, `compose*.y*ml`, `.github/workflows`, `vercel.json`, `fly.toml` | How it's built, run and deployed today |
| `.env.example`, config modules | External services (DB, cache, queue, auth, payments, AI providers) — names only |
| README, `docs/`, CLAUDE.md / AGENTS.md | Intended product, binding architecture rules |
| Routes/pages, DB migrations/schema | The real feature set and data model |

Then run it (or its tests) once. A stack you haven't seen run is a guess.

## 2. What to check

For each layer, note the **current state** and whether it fits **this project's** requirements:

- **Versions:** framework and runtime vs current stable and EOL dates (Node LTS, Python, PHP, Laravel/Next/Django majors). Read the release notes before recommending a major upgrade.
- **Security:** `npm audit --omit=dev` / `pip-audit` / `composer audit` / `govulncheck`. Secrets in code or history. Auth: token lifetimes, cookie flags, password hashing, rate limits, CORS.
- **Fit to requirements:**
  - realtime needs (websockets/SSE vs polling)
  - background jobs (a queue vs in-request work)
  - search (DB LIKE vs full-text)
  - file storage (local disk vs object storage)
  - i18n/RTL if Arabic users
  - offline/mobile needs
  - SEO (SSR/SSG vs SPA)
- **Quality:** type checking, lint, formatting, tests (exist? pass? cover the core?), env validation at startup, error handling, logging.
- **Performance:** N+1 queries, missing indexes, bundle size, image handling, caching.
- **DX/ops:** one-command dev start, migrations, seed data, healthcheck endpoint, CI.

## 3. Writing the recommendations

`ENHANCEMENTS.md` table columns: **#, finding, why it matters here, change, effort (S/M/L), risk, quick win?**

Rules:
- Every row cites evidence (file:line, command output, version number).
- Prefer upgrading in place over replacing. A library swap needs a requirement the current one can't meet, or a security/EOL reason.
- Group by: must-fix (security/broken) → should (EOL, fit) → nice-to-have.
- Estimate honestly; a framework major upgrade on a big app is L.

## 4. Doing the changes

- Quick wins: apply, run the project's checks (typecheck, tests, build), report the diff summary.
- Big ones (after the user's yes): one change per branch/worktree, a plan file first, tests green after each, verify in the browser. Follow the user's worktree rules (real installs, copy the lockfile, clean up after merge).
- Refactor mode: map the current architecture first (module boundaries, data flow), agree on the target shape with the user, then move in small steps that each keep the app running.
