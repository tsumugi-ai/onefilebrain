# Hosting the demo — publish runbook (prepared, NOT yet published)

Status: **ready to publish, deliberately unpublished.** Per the
submission plan, the demo goes public at submission time
(2026-12-11 night), together with the GitHub push and the Devpost
entry. Everything below has been verified locally; publishing is a
single push plus one settings toggle.

## What gets published

`demo/deploy/` — assembled by `demo/make_deploy.sh` (14 files,
7.4 MB): `index.html`, `app.js`, `style.css`, `world.cypher`,
`real_world.cypher` (the store switch loads the 563-node real-world
store into the same engine), and the vendored Relate WASM engine
under `vendor/`. No CDN, no keys, no build step. Every reference is
relative (`./...`), so it works from any subpath — the exact
condition GitHub Pages imposes.

## Verification already done (2026-12-09)

- Served from a **subpath** (`http://localhost:8768/onefilebrain/`,
  deploy dir mounted under a prefix): index and all assets 200, the
  WASM engine boots, stats read 74 nodes / 166 relationships, and
  the graph renders — screenshot: `docs/demo-subpath-screenshot.png`.
- Served from the root path as well — screenshot:
  `docs/demo-screenshot.png`.
- The Node WASM test passes against the deploy tree itself
  (ALL TESTS PASSED).

## Publish steps (submission night)

1. `./demo/make_deploy.sh` — rebuild `demo/deploy/` from the final
   tree (idempotent).
2. Push the repository to GitHub (the submission push).
3. Repo **Settings → Pages → Source: GitHub Actions**. The prepared
   workflow `.github/workflows/pages.yml` uploads `demo/deploy/` as
   the Pages artifact on every push to `main` (or via manual
   dispatch) and deploys it.
4. Expected URL shape: `https://<owner>.github.io/<repo>/` — paste
   it into the Devpost "live demo" field and into SUBMISSION.md.
5. Smoke-test the public URL: header badge "Real Relate WASM
   engine", stats 74 / 166, click Q1 and confirm the CockroachDB
   answer with the yellow proof path.

## Fallbacks (any one is enough)

- **Netlify Drop / Cloudflare Pages / Vercel:** upload or point at
  the `demo/deploy/` directory as-is; no configuration needed.
- **Any static file host / S3:** copy `demo/deploy/` contents to the
  bucket root or a subfolder; relative references keep it working.

## After publishing

Record the live URL in `SUBMISSION.md` (replacing the
"published at submission time" note) and in the Devpost entry, and
note it in `docs/cold-run-log.md` for the record.
