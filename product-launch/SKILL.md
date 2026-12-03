---
name: product-launch
description: End-to-end launch pipeline for any project, new or existing — read the code, identify the stack and framework, understand what the product does, audit whether the framework/libraries fit the requirements and propose (then apply, on approval) enhancements or a refactor, dockerize it if there is no Docker setup, run it and verify it in a real browser, make a product demo video with the product-demo-video skill, hand over a one-take Gemini TTS script, cut the recorded voice into the final video, and build + deploy a landing page with the video to GitHub Pages via GitHub Actions. Use whenever the user wants to "take a project all the way", "launch", "اعمل للبروجكت كله", "شوف البروجكت وظبطه ودوكره واعمله فيديو ولاندينج", or starts on a new/existing project and wants the full kit (enhance → docker → run → video → landing → voice script), even if they only name some of the steps.
---

# Product launch: understand → enhance → dockerize → run → video → voice → landing

One skill that takes a project from "a folder of code" to "running in Docker, filmed, narrated and on a public landing page". Each phase ends in a **gate**: a short report to the user, and for anything big or outward-facing, an explicit yes before going on.

Work in the project's repo. Keep a task list with one step per phase. If the user keeps a task tracker, log the work there.

## Owner's standing rules (from their CLAUDE.md, apply always)

- Never print, commit or paste secrets (`.env` values, API keys, tokens). Read `.env` only to check whether a key *exists*.
- Commit only when asked; local checkpoint commits are fine if you say so. **Never push or deploy without an explicit yes in this conversation.**
- Verify UI in a real browser at desktop width **and 375 px**. Say plainly what was not verified.
- Videos: **no music, ever**. Final files go under `~/videos/product-videos/<product>/`.
- Respect the project's own CLAUDE.md / AGENTS.md: it overrides the defaults here.

## Phase 0 — Intake (one message, then go)

Decide from the user's words and the repo, ask only what you can't tell:
- **Mode:** new project, existing project to launch, or existing project to **refactor** (then Phase 2 is the main work).
- **Scope:** which phases they want. Default: all.
- **Audience and call to action** for the video and landing page (sign-up URL, repo, store link).
- **Language:** default Egyptian Arabic narration + Arabic-first landing page with an English toggle.

## Phase 1 — Understand the product

Read `references/stack-audit.md` §1. Produce a short **Product brief** (keep it in the chat, and write it to `docs/launch/BRIEF.md` if the repo has a docs folder):
- What it does in one sentence, who it's for, the 4–6 screens/flows that matter.
- Stack table: languages, framework + version, DB, cache, queues, auth, build tool, test runner, how it runs today.
- How to run it **isolated** (test ports, seed/demo data, test flags) so filming never touches real data.

## Phase 2 — Audit and enhance the stack

Read `references/stack-audit.md` §2–4. Check the framework and key libraries against what the project actually needs (versions/EOL, security advisories, perf, DX, missing pieces like tests/lint/types/env validation, and whether a different library fits the requirements better).

Write `docs/launch/ENHANCEMENTS.md` (or show it in chat): a ranked table of **finding → why it matters for *this* project → change → effort → risk**. Split it into:
- **Quick wins** (patch bumps, config, missing scripts, lint/type fixes): do them, run the checks.
- **Big changes** (major upgrades, framework or library swaps, refactors, data-model changes): **gate — ask before doing any**. For a refactor, write a plan per change (`docs/<plans dir>/NN-*.md` if the project has one) and do it on a branch/worktree, one change at a time, with tests green after each.

Never swap a framework just because something newer exists. A recommendation needs a concrete reason tied to the requirements.

## Phase 3 — Dockerize (only if missing or broken)

Read `references/dockerize.md`. If there's already a working `Dockerfile`/`compose.yaml`, use it and only fix what's broken. Otherwise add: a multi-stage `Dockerfile` per service, `compose.yaml` with the app + its DB/cache, healthchecks, a migrate/seed step, `.dockerignore`, and `.env.example` (placeholders only). Gate: `docker compose up -d --build` is healthy and the app answers.

## Phase 4 — Run and verify

Start it (Docker, or the launch.json preview), seed a demo account and demo data, and walk the main flows in the browser at desktop and 375 px. Fix what's broken before filming: a video of a bug is worse than no video. Report what works and what you couldn't test.

## Phase 5 — Product video

Invoke the **`product-demo-video`** skill and follow it fully (storyboard, real footage via Playwright, clay stage, preview before render). Additions learned on real launches:
- Film with a **demo account you create** (signup script, secrets to mode-600 files, never stdout). Re-save the browser storage state after every run if the app rotates refresh cookies.
- An app with an AI/assistant integration (MCP, API) looks best as a **split screen**: the assistant on one side, the real site on the other, both live.
- Build the storyboard and a **silent draft** first, so the voice script can be timed to real footage.

## Phase 6 — Voice: one-take script, then cut

Read `references/one-take-voice.md`. Give the user **one** script to record in Gemini TTS in a single take (style instructions + all paragraphs with ~1.5 s pauses), saved as `video/VOICE_OVER_ONE_TAKE.md`, and say clearly that you'll cut it yourself. When the WAV arrives: keep the original in `vo_src/`, clean it, split with `scripts/split_take.py`, verify each cut by transcript, then build and render the final video. If the clips run longer than the narration, speed footage up with per-scene `fps` rather than cutting meaning.

Deliver: 1080p MP4 + a ~1280p web copy + poster into the motion-graphic folder, and send the MP4 with SendUserFile. Name the weakest part in one line.

## Phase 7 — Landing page on GitHub Pages

Use the **landing-notebook** skill for the look (the Notebook design system: cream paper, paper cards, marker strokes, sticky notes; a product brand colour may replace the marker orange only) and read `references/landing-page.md` for the deploy. Restyle the project's site if it has one; otherwise start from landing-notebook's `assets/starter/` (`assets/landing/` here is the older MindSpace clay version), with: hero, the video (hidden if it 404s), 4–6 feature cards, how-it-works/integration steps, FAQ, footer. Arabic-first RTL with an English toggle unless told otherwise. Verify at desktop and 375 px, Arabic and English, light and dark.

Deploy with `assets/pages-workflow.yml`. **Before pushing:** gate on the user's yes; check repo visibility and plan (Pages on a private repo needs a paid plan); if the user chooses to make the repo public, **scan the whole pushed history for secrets first** (`references/landing-page.md` §Secret scan). Then confirm the live URL returns 200 for the page and the video, and give the user the link.

## Phase 8 — Wrap up

- Commit the sources (storyboard, lines, tour, scripts, landing page), not generated media. Push only on a yes.
- If the user keeps a task tracker, log one entry per phase with links (live URL, video path, commits).
- Final message: live link, video path, the voice script location, what was enhanced, what's left or unverified.

## Pitfalls that already cost time

| Trap | Fix |
|---|---|
| GitHub Pages "Upgrade or make this repository public" | Private repo on free plan has no Pages. Options: make public (secret-scan first), a separate public site repo, or a paid plan. |
| "Artifact storage quota has been hit" | Account-wide quota for private repos, recalculated every 6–12 h. Public repos don't count. |
| Making a repo public | Exposes **every pushed branch and all history**. Scan first; sample keys in docs count. |
| GitHub danger-zone dialogs don't open in the built-in browser pane | Ask the user to click it (10 s), or use `gh` if installed. |
| Vite site under `/<repo>/` | Set `base` from an env (`SITE_BASE`) and use relative asset paths (`./media/...`). |
| Large video in the repo | Ship a ~5 MB 1280p web copy, `preload="metadata"`, a poster frame. |
| One-take TTS pauses ≠ paragraphs | Align cuts by character count + transcript check (`split_take.py probe`). |
| `ffmpeg -ss` before `-i` with `-to` gave empty cuts | Use output seeking: `-i src -ss a -to b`. Keep the source in `vo_src/`, never clean it in place. |
| Arabic line starting with a Latin word renders out of order | `unicode-bidi: plaintext` on mixed blocks, and don't start an Arabic line with Latin. |
