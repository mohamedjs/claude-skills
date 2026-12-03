# Landing page + GitHub Pages

## Build

The look comes from the **landing-notebook** skill (`notebook.css`, `marks.js`, fonts, starter page). What follows is the structure and the checks.

- Reuse the project's site app if it has one (e.g. `apps/site`), else copy `assets/landing/` (index.html, landing.css, landing.ts, vite.config.ts, package.json; run `npm install` there so a lockfile exists for `npm ci`) into `site/` and restyle it with the product's design system: its palette tokens, fonts, radius/shadow language. No hex literals outside the token block, light + dark via `prefers-color-scheme`.
- Sections:
  1. Header: logo, nav, language toggle.
  2. Hero: one-line promise, a short lead, two CTAs, a visual made of the product's own elements.
  3. The video: `controls playsinline preload="metadata" poster`, and hide the section if the source errors.
  4. 4–6 feature cards.
  5. How it works or integration steps (with a copyable snippet if there's a CLI or API).
  6. FAQ (`<details>`).
  7. Footer with legal links.
- i18n: the Arabic copy lives in the HTML (`data-i18n` keys) and the English lives in a dictionary in TS. `apply(lang)` sets `lang`, `dir`, the title and the texts. Store the choice in localStorage inside try/catch.
- RTL: `dir="rtl"` on `<html>`, logical CSS properties (`margin-inline`, `inset-inline`). Mixed Arabic/Latin blocks get `unicode-bidi: plaintext`. Arrows flip per direction.
- Media in `public/media/`: the ~1280p MP4 (~5 MB), a poster frame from the most telling moment, and the logo. Use relative paths (`./media/...`).
- Vite `base` from `process.env.SITE_BASE || './'`, so the same build works at `/` and at `/<repo>/`.
- Verify: `npm run build` passes, there are no broken links, and the page works at desktop and at 375 px (no horizontal scroll: `scrollWidth === clientWidth`), in Arabic and English, light and dark.

## Deploy

1. Copy `assets/pages-workflow.yml` to `.github/workflows/site.yml`. Set the site path, the build command and `SITE_BASE: /<repo>/`.
2. **Gate:** pushing needs the user's yes.
3. Check the repo: `curl -s https://api.github.com/repos/<owner>/<repo>` (or `gh repo view`). Note `private` and whether Pages exists (`/pages` returns 404 when it's off).
   - Private on the free plan: no Pages. Offer:
     - (a) Make the repo public, after the secret scan below.
     - (b) A separate public repo with only the built site.
     - (c) A paid plan.
4. Enable Pages: Settings → Pages → Source **GitHub Actions**. The browser pane can do this one. The danger-zone visibility dialog may not open there; then ask the user to click it.
5. Push, or re-run the failed workflow run from its page (Re-run jobs → Re-run all jobs).
6. Poll `GET /repos/<o>/<r>/actions/runs/<id>` until it completes, then `curl -o /dev/null -w '%{http_code}'` the page and `curl -I` the video. Both must return 200.
7. Re-check the live page in the browser at desktop and 375 px. Give the user `https://<owner>.github.io/<repo>/`.

If the error is "Artifact storage quota has been hit": the quota is account-wide for private repos and recalculates every 6–12 h. Making the repo public, or deleting old artifacts, frees it.

## Secret scan (before making a repo public)

Making the repo public exposes **all pushed branches and their full history**.

```bash
git fetch -q origin
git log --remotes=origin --name-only --pretty=format: | sort -u | grep -Ei '(^|/)\.env($|\.)|secret|credential|\.pem$|\.key$|id_rsa'
git log -p --remotes=origin | grep -E '^\+' | grep -Eo '(sk-or-v1-[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}|eyJhbGciOi[A-Za-z0-9_.-]{40,}|xox[bap]-[A-Za-z0-9-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|[A-Z_]*(SECRET|KEY|TOKEN|PASSWORD)=[^ $<{]{8,})' | sed -E 's/(.{14}).*/\1…/' | sort | uniq -c
```

- Print only truncated values. To tell whether a hit is live, compare it with the current `.env` inside the shell (`[ "$cur" = "$v" ]`) and print only same/differs.
- A live key in history: **stop.** Tell the user to rotate it first. Rewriting history doesn't help once it's been pushed.
- A sample value in the docs: replace it with a placeholder and commit.
- Use gitleaks or trufflehog if they're installed.
