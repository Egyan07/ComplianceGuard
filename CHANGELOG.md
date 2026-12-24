# Changelog

All notable changes to ComplianceGuard will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Unreleased]

### Changed

- **HIPAA Security Rule table audited against 45 CFR Part 164 Subpart C** — all 51
  descriptions now match the regulation's exact text, the four missing implementation
  specifications are added (47 to 51), and a golden test pins all 51 IDs,
  descriptions and specification types. The Settings card and docs read 51.
- HIPAA Security Rule evidence table audit by [Venkata Narsimha Bharghav Nukala](https://github.com/Venkata-Narsimha-Bharghav-Nukala).

## [4.3.2] — 2026-11-26

### Added

- Anonymous install count. Release builds send one ping a day carrying a random install id, the app
  version, the platform and the architecture, so the install number can be measured instead of inferred
  from download counts. It carries no hostname, username, IP address or evidence data. A first-run notice
  says so, `CG_TELEMETRY_ENABLED=0` stops it permanently, and enterprise licences never report. See
  `docs/install-telemetry.md`.

## [4.3.1] — 2026-11-14

### Fixed

- **Scheduled collection now writes NIST evidence** — the scheduler processed
  frameworks 1-4 only, so a NIST evaluation on the desktop had no evidence to
  score. It now processes framework id 5 as well, seeds the
  `compliance_frameworks` row the evidence foreign key requires, and the
  completion notification reports the framework count instead of a hardcoded
  four.

## [4.3.0] — 2026-11-14

### Added

- **NIST CSF 2.0 as a fifth framework** — 74 subcategories covering Govern,
  Identify, Protect, Detect, Respond and Recover ship in
  `shared/frameworks/nist_csf2_controls.yaml`, load in the desktop framework
  browser and the web Frameworks page, and appear in the evidence upload dialog.
- **NIST evaluations** — `POST /api/v1/nist/evaluate-from-evidence` scores the
  framework from stored evidence exactly like the other four, and the desktop
  canonical engine accepts framework id 5, so NIST scores in web and desktop mode.
- **NIST in the dashboard and history** — the score hero, trend chart, sidebar
  and evaluation history all offer NIST, including `?fw=5` deep links.
- Schema, invariant and golden subcategory-ID test suites for the NIST table,
  plus a control-to-evidence mapping document.

### Fixed

- Web-mode ControlHeatmap now shows control titles and categories, and the
  hybrid assessment-mode invariant is enforced.
- Percent signs are escaped when handing database URLs to Alembic.
- The Playwright E2E job is pinned to ubuntu-24.04 so Chromium installs.

### Changed

- Dependency bumps: electron is unchanged, but aiosmtplib 5.1.3,
  boto3/botocore 1.43.111, sentry-sdk, python-dotenv, psycopg2-binary,
  framer-motion 13.2.0, @types/node 26.5.1 and gitleaks-action v3.
- The BSL Licensed Work section now states its change-date range and the
  contribution terms.

## [4.2.4] — 2026-09-13

### Fixed

- **Web mode: the Frameworks page works in the browser** — it only ever
  called the Electron IPC bridge, so web users saw "Electron API unavailable".
  It now fetches the same canonical framework data (SOC 2, ISO 27001, HIPAA,
  GDPR) from the backend's public framework endpoints, normalised to the
  desktop shape so both modes render identically.
- **Web mode: evidence uploads now actually score** — the `/evidence/upload`
  endpoint bound its `evidence_type`/`title`/`control_id` parameters as query
  parameters, so every multipart form field the web upload dialog sent was
  silently ignored and all web uploads were stored as the non-scoring
  `manual_upload` type. Form fields are now the primary contract (query
  params remain supported for scripts). A web upload of a control's required
  evidence type now moves that control's evaluation.
- **Web mode: the ControlHeatmap renders after an evaluation** — per-control
  results (score, status, gaps, assessment mode) were computed by the engine
  but dropped from the persisted evaluation, so the web heatmap had no data.
  They are now stored on the record and served by both the evaluate response
  and evaluation history (additive; legacy rows serialize as null and are
  never re-scored).
- **Web mode: Evaluate works without the desktop app** — the API dispatcher
  threw "requires the desktop application" in web mode; it now routes to the
  backend evaluate endpoint, which runs the same canonical engine.
- **Environment-variable boot blockers** — comma-separated list env vars
  (`ALLOWED_FILE_TYPES`, `CORS_ORIGINS`, …) no longer crash pydantic-settings
  when set at machine level; template placeholder AWS credentials
  (`your-aws-secret-access-key`) are treated as unset instead of tripping the
  key-pair validation; and a real credential pair declared in either field
  order now validates correctly (the pairing check moved to a model
  validator).

### Changed

- **Web-mode UX polish** — the Cloud page's free-tier empty state now
  explains what fleet sync actually offers and carries an "Upgrade to Pro"
  action (it previously had no action at all); the Dashboard's empty score
  card shows a 3-step "upload → evaluate → track" hint for first-run users;
  and the web Dashboard notes that OS-level collection, PDF export, and
  cloud sync live in the desktop app instead of silently hiding those
  buttons.
- **Dashboard environment detection is call-time, not import-time** —
  Dashboard, DashboardHeader, useDashboard and the api dispatcher evaluate
  Electron availability per call, so the UI reflects the actual environment
  (and behaves correctly under tests and HMR).

## [4.2.3] — 2026-09-12

### Fixed

- **HIPAA safeguard ids no longer overlap control titles** — the heatmap's
  control-id column used a fixed width sized for short SOC 2 ids (`CC6.1`), so
  long HIPAA ids (`164.308.a.1`) painted over the adjacent title. The column
  now sizes to the longest id in the evaluation (floored at the SOC 2-era
  width) with overflow clipping, keeping titles aligned for every framework.
- **Dark mode no longer flashes white at launch** — the Electron window
  hardcoded a white background, so dark-mode users saw a white flash before
  the renderer mounted. The window now paints the dark canvas from the first
  frame when the OS requests dark.
- **About section shows the CG brand mark and no "Beta" chip** — the Settings
  About header used a generic stock shield icon, and the beta label was stale
  three stable releases in.
- **Favicon shows the full CG monogram** — it previously rendered a lone "C".

### Changed

- **UI polish pass** — slim branded scrollbars (replacing chunky OS defaults),
  a consistent keyboard focus ring on interactive elements, branded text
  selection color, semantic status dots on history-row control counts, and a
  soft tinted disc behind empty-state icons.

---

## [4.2.2] — 2026-09-12

### Fixed

- **Manual evidence now files under the selected framework** — the Upload
  Evidence dialog listed SOC 2 controls regardless of the active framework and
  hardcoded `framework_id: 1` on submission, so GDPR/ISO/HIPAA evidence was
  silently stored as SOC 2 evidence and never counted toward its framework's
  evaluation. The dialog is now framework-aware (controls, canonical evidence
  types, labels, and the submission framework id all follow the selection);
  the underlying per-framework catalog ships for all four canonical frameworks
  (221 controls) generated from `shared/frameworks/`.
- **The Controls section follows the evaluated framework** — the heatmap no
  longer hardcodes the SOC 2 taxonomy: groups, titles, and header derive from
  the evaluation's own control results (GDPR articles, ISO A.5–A.8, HIPAA
  164.x render with their canonical names), and one-click remediation is
  offered only where a script genuinely exists (SOC 2). Both canonical engines
  now emit `control_title`/`control_category` per result (Python/JS parity
  tested), which also fixes non-SOC 2 PDF reports rendering empty control
  titles and a leftover fabricated "Confidentiality & Availability" category
  label in the report legend.
- **PDF export follows the selected framework** — export used a hardcoded
  framework id, so exporting with a non-SOC 2 framework selected produced a
  SOC 2 report. PDF report status chips render canonical labels (Compliant /
  Partial / Non-compliant / Not assessed) instead of raw engine values.
- **Dark Mode toggle in Settings works** — the color-mode hook was local
  `useState`, so the Settings toggle wrote its own private copy of the mode
  and never changed the app theme (the Topbar moon button worked because App
  owned the only state the ThemeProvider read). Mode state moved to a shared
  provider with the same hook API; a regression test pins the cross-surface
  sync.
- **Switching frameworks no longer shows a stale evaluation** — the previous
  framework's score/control list stayed on screen under a new selection until
  the next evaluation; the evaluation now clears on an actual framework
  change.
- **Evaluation History honours the `?fw=` deep link** — the page kept a local
  framework selector, so the sidebar framework switcher and Dashboard deep
  links had no effect on it.
- **Settings → Compliance Frameworks copy corrected** — it still advertised
  the fabricated "Confidentiality & Availability" category and the old
  54/47-control ISO 2013 structure; it now states the real taxonomies
  (SOC 2 2017 TSC 43 criteria, ISO/IEC 27001:2022 93 Annex A controls).
  Upgrade-dialog copy no longer claims "54 controls" or SOC 2-only evidence
  mapping.
- **CI: the generated-catalog drift test covers all four frameworks** and is
  scoped per catalog block, so per-framework catalogs cannot drift from the
  canonical YAMLs undetected.

## [4.2.1] — 2026-09-12

### Fixed

- **SOC 2 taxonomy corrected to the real 2017 Trust Services Criteria** — the
  previous definition contained fabricated control IDs (`A2.x`/`A3.x`,
  `C2.x`/`C3.x`, `PI2.x`/`PI3.x` and an entire "Confidentiality & Availability
  (CA)" category) and was missing legitimate criteria (CC1.4–CC1.5, CC3.4,
  CC4.2, CC5.2–CC5.3, CC6.4–CC6.8, CC7.2–CC7.5, CC9.2). The active framework is
  now the exact 43-criterion set (33 CC + A1.1–A1.3 + C1.1–C1.2 + PI1.1–PI1.5)
  with authoritative descriptions; a golden taxonomy test locks the ID set in
  CI. Remediation scripts were remapped to the real criteria they support
  (firewall → CC6.6, Defender → CC6.8, audit policy → CC7.2); CC6.3 is
  guidance-only.
- **Evidence coverage is no longer presented as compliance** — scoring now
  carries `assessment_mode` (automatable / hybrid / manual_upload) per
  criterion in both engines (Python and Electron, parity-tested). A
  `manual_upload` criterion cannot become compliant from collector evidence
  alone; UI and reports say "evidence coverage"/"readiness" with a disclaimer
  that this is not a legal or audit determination of compliance. Control
  heatmaps show "Not assessed" instead of the misleading "N/A". "Not assessed"
  criteria keep the established denominator behavior and the all-not-assessed
  overall status (CG-M2) is unchanged.
- **ISO/IEC 27001 updated to the 2022 edition** — the active framework is now
  the full 93-control Annex A (`iso27001_v2022`; A.5 ×37, A.6 ×8, A.7 ×14,
  A.8 ×34) with authoritative titles. The withdrawn 2013 definition is kept
  as an archived taxonomy so historical evaluations render unchanged and are
  never re-scored.
- **GDPR assessment model made honest** — all 38 obligations reclassified by
  what endpoint evidence can actually establish (1 automatable / 3 hybrid /
  34 manual_upload). Organizational and legal obligations (DPO designation,
  data-subject rights, consent, international transfers) are no longer scored
  as satisfied merely because endpoint evidence exists.
- **Framework definitions consolidated to one source of truth** —
  `shared/frameworks/` is the only editable framework home; the backend browse
  loaders and the scoring engine read the same canonical YAMLs the desktop app
  and the generated evidence catalog use (duplicated backend copies removed).
  The shared directory is located by upward search, so the containerized
  backend resolves `/app/shared` and host checkouts resolve `<repo>/shared`
  with the same code.
- **Taxonomy versioning** — evaluations persist `taxonomy_version` and
  `score_semantics` (additive migration; historical rows keep null and are
  serialized as null, never re-scored). The score trend marks the taxonomy
  transition. New evaluations record `"2017 Trust Services Criteria (with 2022
  revised points of focus)"` for SOC 2 and the 2022 Annex A for ISO 27001.
- **README accuracy** — removed the fabricated control tables and the "SOC 2
  Type II fully covered" claim; control tables now reflect the real 43-
  criterion taxonomy; licensing wording corrected to "Source-available
  (BSL 1.1)"; scheduling described as running while the desktop app is open;
  removed a stale `react-transition-group` troubleshooting instruction.
- Backend: `taxonomy_version` and `score_semantics` are now exposed on all
  four framework evaluate/history responses (previously stripped by the
  response model).

---

## [4.2.0] — 2026-09-10

### Changed

- **Breaking:** the rate-limit scale-out guard now refuses production startup
  while the `WORKERS` environment variable is **unset** and no
  `RATELIMIT_STORAGE_URI` is configured. uvicorn's `--workers` flag is
  invisible to the running process, so an undeclared count cannot be assumed
  to be 1 — `uvicorn app.main:app --workers 4` previously bypassed the guard
  entirely and silently multiplied every published limit. Set `WORKERS=1` to
  affirm a single worker, or configure shared limiter storage (Redis), which
  makes the count irrelevant.
- All first-party production configs declare the worker count explicitly:
  `railway.toml` (`WORKERS = "1"`), the backend image (`ENV WORKERS=1` so
  bare `docker run` satisfies the guard), and the enterprise compose stack.
- Declaring `REPLICAS` no longer vouches for the worker count: it says
  nothing about how many uvicorn workers run inside the process.

### Fixed

- CHANGELOG: removed a duplicate `[4.1.0]` section that mistakenly repeated
  the 4.1.1 API-docs-gating entry.

---

## [4.1.1] — 2026-09-09

### Security

- **API docs gated by environment:** `/docs`, `/redoc`, and `/openapi.json` are
  served outside production and disabled in production unless
  `API_DOCS_ENABLED=true`. The OpenAPI schema enumerates every route and
  schema, and public platforms without an nginx layer (e.g. Railway) were
  serving it by default.

### Fixed

- `electron/scheduler.test.js` no longer flakes under load: the two
  end-to-end assertions get a 30s budget, and module state (the 60s interval
  and the in-flight guard) is reset after every test instead of leaking.

### Documentation

- README rewritten for accuracy: corrected the stale `localhost:8000/docs`
  pointer, merged the duplicated audience sections, rebuilt the Roadmap, and
  fixed the managed-hosting contradiction in "Not a Good Fit If".
- deployment.md: corrected DB pool defaults (5/5), documented the health
  endpoint's 503 readiness semantics and /metrics access control, noted the
  published frontend port 3000, documented the image's entrypoint migration
  behavior, and fixed the multi-worker examples that bypassed the scale-out
  guard by using uvicorn's `--workers` flag without the `WORKERS` env var.
- SECURITY.md: supported-versions table refreshed for 4.x; security-model
  bullets aligned with the current session, token-hashing, rate-limit, and
  metrics controls.

## [4.1.0] — 2026-09-09

### Security

- **Web session hardening (H-1):** the browser access token is now held in
  memory only; it is never written to localStorage/sessionStorage/IndexedDB.
  The persistent session is the HttpOnly, SameSite=Strict refresh cookie;
  page reloads silently re-authenticate through it. The refresh token is no
  longer returned in JSON responses to browser clients (desktop clients
  presenting `X-Client-Type: desktop` are unaffected). CORS now allows
  credentialed requests for the explicit `CORS_ORIGINS` allowlist to support
  the cookie flow.
- **`/metrics` access control (H-3):** the Prometheus endpoint now serves only
  loopback scrapes (or subnets listed in `METRICS_ALLOWED_IPS`); everyone else
  gets 403. nginx additionally blocks `/metrics` (and the API schema docs)
  from the public internet.
- **One-time email tokens hashed at rest (M-2):** password-reset and
  email-verification tokens are stored as SHA-256 hashes; a database read
  leak no longer yields usable reset/verification links. Outstanding
  pre-upgrade links continue to work.
- **Refresh-cookie Secure flag (M-5):** derived from `ENVIRONMENT` (or an
  explicit `COOKIE_SECURE` override) instead of `DEBUG`.
- **Scale-safe rate limiting (M-3):** production deployments scaled out
  (`WORKERS>1` or `REPLICAS>1`) refuse to start without shared limiter
  storage (`RATELIMIT_STORAGE_URI`), so published limits can no longer be
  silently multiplied per process.
- **Machine-limit race (M-4):** duplicate `(user_id, hostname)` syncs are now
  resolved by the database unique constraint with graceful recovery instead
  of a count-then-insert race.
- **Electron secure-storage fallback (M-1):** when no OS keychain is
  available the desktop app no longer presents a machine-derived-key fallback
  as secure storage; persistence is refused (with an explicit opt-in escape
  hatch) so tokens can't be silently downgraded.
- **nginx request limits (M-8):** `client_max_body_size` is set explicitly to
  match the backend's evidence-upload contract.
- **Production compose (M-6/L-2/L-3):** the backend's :8000 port is no longer
  published to the host (nginx on the internal network is the only path), the
  frontend image runs as non-root with a pinned `serve` version, and dev
  source mounts were removed from the production configuration.

### Fixed

- `/health` returns HTTP 503 when the database probe fails (L-4) so
  orchestrators can act on readiness, with the JSON body unchanged.
- `/evidence/summary` computes totals via SQL aggregation instead of loading
  every collection row into memory (L-5).
- Passwords are validated against bcrypt's real 72-**byte** input limit (L-6);
  multibyte passwords are measured in bytes.
- Client-supplied `X-Request-ID` values are normalized and capped at 64 safe
  characters before being echoed into logs/headers (L-7).
- Registration no longer confirms whether an email already exists (L-1).
- Dead code and hot-path f-string logging removed from the evidence mapping
  (L-8).

### Added

- gitleaks secret scanning in CI (pushes scan full history; releases gate on
  it), alongside the existing packaging/env-example secret guards.
- Prometheus alerting rules (`monitoring/alerts.yml`) and a minimal scrape
  config (`monitoring/prometheus.yml`) covering API error rate, auth-failure
  spikes, latency, and availability.
- Dependency security: `js-yaml` bumped to 4.3.2 (GHSA-2883-xcg3-v3hh).
  The react-router 6.x moderate advisories remain accepted (v7 migration is
  a separate effort; not exploitable in this SPA).

## [4.0.0] — 2026-09-05

### Security

- **License key verification updated** — Pro/Enterprise keys issued before
  v4.0.0 are no longer accepted and must be re-issued (contact support for a
  replacement key). License-signing key material is now generated and stored
  outside the application package, and release builds are automatically
  scanned for signing material.

### Added

- `ALLOWED_HOSTS` is now enforced when configured: requests with a Host
  header outside the allowlist are rejected with HTTP 400.
- Web evidence collection now reports explicit `not_configured` / partial /
  failed states instead of presenting an empty run as a success.
- Production deployments refuse to start when email delivery is disabled,
  instead of creating accounts that can never complete verification.

### Fixed

- Evaluations with no assessed controls are now shown as **Not Assessed**
  (neutral) across the dashboard, history, and reports — no longer as a red
  failed state.
- Web evidence items now show their real status (compliant / non-compliant /
  error) instead of always appearing compliant.
- The dashboard now shows an explicit load-error banner when the backend is
  unreachable, instead of appearing as an empty healthy workspace.

## [3.9.2] — 2026-09-04

### Fixed

- **Evidence collection failing on every platform** — auto-collected evidence
  is stored by evidence type with `control_id = null` (the canonical engine
  maps types to controls at scoring time), but the `evidence_items` schema
  still declared `control_id NOT NULL`, so the first insert threw
  `NOT NULL constraint failed: evidence_items.control_id` and collection
  never completed (regression introduced in the v3.9.0 redesign). `control_id`
  is now nullable on fresh databases, with an idempotent migration that
  rebuilds existing tables on first launch (existing evidence is preserved).
  Manual evidence uploaded against a specific control is unchanged.
- **Enterprise audit trail missing collection events** — the tamper-evident
  hash chain never recorded `evidence_collected` events because the evidence
  processor passed the database wrapper instead of the raw connection; the
  audit service now accepts either handle.

## [3.9.1] — 2026-09-04

### Added

- **Linux support** — native evidence collection on 64-bit Linux across all 8
  categories: system info (`/etc/os-release` + `uname`), security settings
  (`login.defs`, PAM common-password/system-auth, auditd, sshd policy),
  event logs (journald last 24h + auth/syslog fallback), services (systemd
  running units + `is-active` probes for ssh/cron/rsyslog/firewall/
  unattended-upgrades), firewall (ufw status + iptables/nftables fallback),
  pending updates (apt/dnf/pacman + reboot-required), user accounts
  (`/etc/passwd` UID ≥ 1000 + sudo/wheel groups + last logins), installed
  software (dpkg/rpm/pacman + running processes), network (iproute2
  interfaces/ports/routes), and file permissions on critical `/etc` paths.
  `electron/system/collector.js` now routes `linux` to the new collector with
  the same 10-bucket schema and `Promise.allSettled` error isolation as
  Windows/macOS; evidence titles are now platform-aware instead of
  hard-coded "Windows". New `electron/linux.test.js` (25 tests) mirrors the
  macOS suite; `collector.test.js` gained the linux dispatch case.
- **Linux distribution** — new `build.linux` target (AppImage + .deb),
  `package:linux` script (`--publish never`), and a `release-linux` CI job
  that uploads the AppImage, `.deb`, and `latest-linux.yml` to the draft
  release; `release-integrity` now verifies and checksums the Linux artifacts
  alongside the Windows/macOS ones. AppImage builds auto-update on quit
  (latest-linux.yml + sha512); `.deb` installs upgrade via reinstall.
- **Linux collector registered in the evidence vocabulary** — the six
  collector-produced canonical types (`event_logs`, `firewall_configs`,
  `network_configs`, `security_policies`, `system_configs`,
  `user_provisioning`) now list `linux_collector` as a producer in
  `shared/frameworks/evidence-vocabulary.json`.

## [3.9.0] — 2026-09-03

### Changed

- **Visual redesign — one design system across the app** — a single
  ThemeProvider and typography (Inter) everywhere, including the auth pages;
  canonical semantic status colors (one success/warning/error language, no
  independent color dialects); a unified 0-100 score scale with canonical
  bands (≥85 Good Standing, ≥70 On Track, <70 Needs Attention) shared by the
  hero status chip, trend-chart zones, and history list; a 6/8/12px radius
  system; flat primary buttons (gradient CTAs removed); improved contrast and
  readability; and dead Tailwind/shadcn scaffolding removed.
- **Distinctive data surfaces** — the control heatmap now reads as a ledger
  with state rails, quiet healthy rows, and live per-category counts; evidence
  rows carry a document-record grammar and route statuses through the shared
  token `StatusChip`; cloud machine statuses use the same token grammar;
  Framework Browser detail labels are readable (no more uppercase
  micro-overlines) and its dark-mode surface leak is fixed.
- **Shell polish** — Settings now uses the shared PageHeader, and its sidebar
  context navigation is real anchor navigation (items previously did nothing
  and were in the wrong order).

### Fixed

- **GDPR framework selection in desktop app** — the Electron framework picker now
  correctly routes GDPR evaluations to the scoring engine, and evidence collection
  properly targets the selected framework instead of defaulting to SOC 2.
- **Cross-surface score consistency** — history/trend rows previously
  classified by the engine's ≥90 status vocabulary while the hero and chart
  used the ≥85 band, so scores 85-89 could read "On Track" inside the green
  zone. All surfaces now classify from the score via the canonical bands.

---

## [3.8.0] — 2026-08-20

### Added

- **Electron processing test suite** — 74 new tests for the canonical engine,
  evidence processor, report generator, remediation scripts, and evidence
  vocabulary modules.

### Changed

- **Release CI hardening** — Windows installer uploads now use `gh release upload`
  instead of electron-builder's unreliable GitHub publisher, preventing race
  conditions across multi-target builds. Invalid `win.publisherName` removed
  for electron-builder 26 schema compliance.

### Fixed

- **Security hardening** — migration guide hardened, error handling improved,
  input validation tightened across API endpoints.

### Docs

- Added `docs/deployment.md` production deployment guide (Railway, Docker
  Compose, Render, manual VPS).
- Added `docs/migrate-sqlite-to-postgres.md` migration guide.
- Fixed framework file paths in documentation.

---

## [3.7.0] — 2026-08-16

### Changed

- **Phase 11 — evidence vocabulary & production integrity**
  - **One authoritative evidence vocabulary** — the upload catalog is now
    GENERATED from the canonical shared data (`shared/frameworks/soc2_controls.yaml`
    + `evidence-vocabulary.json` via `scripts/generate-evidence-catalog.mjs`).
    The 97 evidence types the old UI offered that the engine could never score
    are gone; every selectable type is a canonical scoring input. CI verifies
    catalog freshness (`npm run check:evidence`).
  - **Unknown evidence types are rejected, not silently stored** — both the web
    upload API and the desktop `process-manual-evidence` path validate the type
    against the canonical vocabulary (rejecting with a clear error), so
    dead types can never enter persistence again.
  - **Framework browser consolidated onto the canonical data** — `electron/ipc/
    frameworks.js` now loads `shared/frameworks/*.yaml` (the duplicate
    `electron/data/*.yaml` was removed). HIPAA `specification_type` and GDPR
    `chapter` display metadata were ported into the shared definitions so no
    data was lost. A parity test proves the browser and the scoring engine can
    never drift.
  - **Legacy 0-1 evaluations display correctly** — pre-Phase-5 records (0-1
    scale, legacy statuses like `partially_compliant`) are normalized to the
    0-100 contract on the read path (history/assessments/trend/report) without
    touching canonical records.
  - **Refresh-token rotation + reuse detection** — every `/auth/refresh` revokes
    the presented token and issues a new one in the same family; replaying a
    rotated token revokes the whole family. The desktop cloud-sync client
    stores the rotated token.
  - **Account-aware login throttling** — per-account windowed throttle with no
    username-enumeration side channel (identical 401 response); complements the
    existing IP limiter without weakening it.
  - **Application-level security headers** — the API now sets
    `X-Content-Type-Options`, `X-Frame-Options`, and `Referrer-Policy` itself
    (defense in depth; nginx unchanged).
  - **Rate-limit deployment honesty** — the Docker image now defaults to ONE
    worker (`WORKERS` env, default 1) so the in-memory rate limiter is not
    silently multiplied; scaling out requires `WORKERS>1` + `RATELIMIT_STORAGE_URI`.
    A config test gates the invariant.
  - **PostgreSQL bound to localhost only** in docker-compose (`127.0.0.1:5432:5432`).
  - **Evidence pipeline documented** — `docs/evidence-pipeline.md` covers the
    collector → type → control matrix and the (honest) manual-evidence ceiling.

- **Phase 1 hardening**
  - **WAL-safe database backups** — desktop `backup()` now uses SQLite's online
    backup API (`better-sqlite3 db.backup`) instead of copying the raw DB file,
    which could silently produce stale backups while `journal_mode=WAL` is active.
  - **Exact-origin Electron navigation validation** — `will-navigate` now uses a
    strict origin allowlist (new `electron/navigation-guard.js`) instead of a
    `startsWith` prefix check that let lookalike origins like
    `http://localhost:5173.evil.com` through. Regression tests included.
  - **Renderer Content Security Policy** — the packaged app's `index.html` now
    ships with a strict CSP meta tag (script-src 'self', no object/frame
    embedding) injected at build time; the dev server is unaffected.
  - **No more internal error leakage** — the `except Exception -> HTTPException(500,
    str(e))` pattern was replaced with a typed exception hierarchy
    (`ComplianceAppError` / `EvaluationError` / `EvidenceCollectionError`), a
    global handler that logs full tracebacks server-side, and safe generic
    client messages. Every response now carries an `X-Request-ID` correlation
    header.
  - **Domain-separated cryptographic keys** — optional `JWT_SECRET`,
    `CREDENTIAL_ENCRYPTION_KEY`, and `AUDIT_HMAC_KEY` settings replace
    `SECRET_KEY` per domain when configured; unset keys fall back to `SECRET_KEY`
    so existing deployments, JWTs, stored credentials, and audit chains are
    unaffected. Credential decryption keeps a tiered fallback for values written
    before the separation.
  - **Desktop distribution & enterprise readiness (Phase 2)**
    - **Electron 28 → 43.4** (15 majors) with `electron-builder` 26 and
      `better-sqlite3` 13 (N-API prebuilds shipped in the npm tarball, so
      `install-app-deps`/`@electron/rebuild` no longer compiles native code
      against the Electron headers — fixes the CI native-build failures on
      Node 22 runners); the full main/preload/IPC API surface was audited for
      28→43 breaking changes (none in use).
    - **Secure auto-update** — new `electron/update-manager.js`: packaged builds
      check for updates 10 s after launch and every 4 h, auto-download, and
      install on quit; disabled in dev. Updates are served from the GitHub
      draft release with sha512 verification (`latest.yml`) and Authenticode
      verification once signing is configured.
    - **Explicit publish + signing config** — root `build.publish` now points at
      `Egyan07/ComplianceGuard` (draft releases), `verifyUpdateCodeSignature`
      set (the publisher name is derived from the signing certificate at
      publish time; a manually-set `win.publisherName` is invalid in
      electron-builder 26's schema), and Windows/macOS signing are env-driven
      (PKCS#12 or Azure Trusted Signing; see `docs/release-and-signing.md`).
    - **Deterministic release publishing (post-3.6.0 release fixes)** — the
      release jobs no longer use electron-builder's GitHub publisher, which
      races across targets, can resolve a different release object than the
      tag implies (leaving uploads invisible to `gh release view`), and
      swallows failures while exiting 0. Jobs now build with `--publish never`
      (which still writes `latest.yml`/`latest-mac.yml` into `dist/`) and
      upload deterministically with `gh release upload --clobber` — same tag
      resolution as the release-integrity job, fails loudly on any error, and
      `--clobber` overwrites stale assets from interrupted runs.
    - **Release CI hardening** — least-privilege workflow permissions,
      `npm ci` in release jobs, Windows installer Authenticode verification
      (fails if credentials were set but the build is unsigned), and a new
      `release-integrity` job that checks both installers exist in the draft,
      computes `SHA256SUMS.txt`, and uploads it.
    - **Windows AppUserModelID** set at startup so toast notifications (update
      prompts, system alerts) surface correctly.
  - **Canonical scoring engine (Phase 4)** — single source-of-truth framework
    data (`shared/frameworks/`): per-framework YAMLs merge the backend control
    metadata with the Electron required-evidence lists, plus an
    `evidence-vocabulary.json` registry (13 canonical types + legacy alias
    translation). Coverage-based scoring implemented in both Python
    (`app/core/canonical_evidence.py`) and Electron
    (`electron/processing/canonical-engine.js`) from the same data, behind the
    `EVALUATION_ENGINE=legacy|canonical` flag (legacy default — zero behavior
    change until flipped). A cross-engine equivalence suite
    (`canonical-equivalence.test.js`) runs a 60-fixture × 4-framework matrix
    through both engines and asserts identical per-control scores, statuses,
    counts, and overall scores (249 assertions).
  - **Canonical scoring end-to-end (Phase 5)** — the canonical coverage engine
    is now the **single scoring path** in both the web API and the desktop app;
    the legacy engines and the `EVALUATION_ENGINE` flag were removed after the
    canonical path was validated across all consumers.
    - **Legacy removed** — `compliance_service.py`, `framework_scoring.py`, the
      four `*_evidence_map.py` maps (plus `evidence_mapping.py`), and the
      Electron `compliance-engine.js` are deleted; the Electron IPC layer,
      `generate-compliance-report` path, and preload bridge now run through
      `canonical-engine.js`/`canonical_evidence.py` only.
    - **Canonical contract everywhere** — responses are 0–100 scores with the
      single status vocabulary `not_assessed / non_compliant / partial /
      compliant`; `not_assessed` controls stay in the overall denominator, so a
      sparse evidence set honestly reflects coverage. The web evaluate
      endpoints, `/evidence/items/{id}/controls` (coverage presence instead of
      legacy base scores), evaluation history, dashboard, and reports all
      consume the canonical contract.
    - **UI/report coverage communication** — score summaries now distinguish
      overall coverage score from compliant / partial / non-compliant /
      not-assessed control counts, so a low score reads as "evidence not yet
      demonstrated", not "you are non-compliant" (ScoreHero, dashboard success
      message, PDF report summary cards).
    - **Inert mappings documented, not forced** — `firewall → HIPAA` and
      `training_records → GDPR` are recorded in `evidence-vocabulary.json` with
      reasons (no HIPAA/GDPR control requires those types); no arbitrary
      evidence requirements were added.
    - **Regression tests** — 14 backend tests pin the canonical behaviors
      (all controls present, `not_assessed` in denominator, 0–100 scale, single
      status vocabulary, alias translation); the 249-assertion cross-engine
      equivalence suite continues to gate Python == JavaScript.
  - **Testing maturity (Phase 6)**
    - **Deletion audit** — the Phase 5 backend unit count drop (337 → 276) is
      fully accounted for: 74 tests covering *removed* legacy code
      (`compliance_service.py` 49, `framework_scoring.py` 11, three evidence-map
      suites 11, SOC 2 service-class 3) minus one obsolete flag-default test,
      offset by 14 new regression tests. Every still-live behavior they covered
      (evaluate, history, control-assessments, trend, compliance level) is
      covered by live API/integration/e2e tests.
    - **Coverage measured & reported** — backend 87.15% (baseline 85%), frontend
      77.4% (baseline 77.4%), Electron 44.1% (first measurement; the untested
      IPC surface is now partly covered).
    - **Exhaustive scoring contract sweep** — a new property test enumerates
      ALL 2^13 evidence subsets per framework and proves the threshold mapping
      (≥90 compliant, 70–89 partial, <70 non-compliant) holds universally, with
      boundary separation (max partial < 90 ≤ min compliant). Plus dedup,
      weight-uniformity, category-aggregation, unknown-type, and inert-mapping
      contract tests (`test_scoring_contract.py`, 20 tests).
    - **Deterministic test environment** — `tests/conftest.py` now strips
      developer-machine env vars that leaked into pydantic-settings
      (`DATABASE_URL`, `AWS_*`, `DB_POOL_*`, `ALLOWED_FILE_TYPES`, ...), so the
      backend suite runs identically on dev machines and CI without manual env
      sanitization; `test_db_pool` freezes its settings inputs explicitly.
    - **Electron suite green on Windows** — the two Windows-only-guard tests in
      `electron/ipc/windows.test.js` now stub `process.platform` so they pass on
      both Windows and Linux hosts (previously Windows runners failed them).
    - **Real IPC coverage for the canonical wiring** — new
      `electron/ipc/compliance.test.js` (8 tests) drives `evaluate-compliance`
      through the real `CanonicalEngine` (evidence translation, persistence,
      per-framework control counts), the Pro gates on history/PDF export, and
      remediation-script validation.
    - **Fixed: web dashboard control-status counts** — the web API responses
      (SOC 2 + ISO 27001 + HIPAA + GDPR) now carry the real
      `partial_controls` / `non_compliant_controls` / `not_assessed_controls`
      (stashed in `evidence_summary.control_counts` so history re-reads them);
      the frontend previously fabricated `partial=0, not_assessed=0` and
      over-counted non-compliant. Regression tests assert the counts round-trip
      through evaluate → history.
    - **Weak assertions strengthened** — ISO 27001 / HIPAA / GDPR evaluate
      tests upgraded from `overall_score > 0` to the full canonical contract
      (0–100 scale, status vocabulary, exact control counts, not-assessed
      bounds for empty vs. populated evidence).
  - **Frontend & code-quality cleanup (Phase 7)**
    - **Zero `any` in production frontend code** (was ~24). Every catch block
      now handles `unknown` via a single shared `getErrorMessage` helper
      (`src/lib/errors.ts`, unit-tested) instead of `catch (err: any)`; the
      axios retry marker, evidence/history/trend mapping, license payloads, and
      the enterprise remediation/audit state are typed against new interfaces
      in `api.types.ts` (canonical `HttpEvaluationResponse`/`HttpEvaluationRecord`,
      `EvaluationHistoryEntry`, `Recommendation`, `LicenseInfoPayload`,
      `RemediationRow`, `AuditEntry`). The typing surfaced and fixed a latent
      mismatch: `ComplianceEvaluation.framework_id` is `number | string`
      (numeric on desktop, canonical id string on web) and
      `LicenseInfo.maxMachines` accepts `null`.
    - **EvidenceUpload slimmed 419 → 341 lines** — the 54-control SOC 2
      catalog, `getCategoryForType`, and the file/text upload payload types
      moved to a co-located `EvidenceUpload.data.ts` (data movement only, no
      behavior change). It is now the only component that was over 400 lines.
    - **Unnecessary casts removed** — `MotionCard`/`MotionButton` props are
      `ComponentProps & MotionProps` (no more `props as any`), the
      `Switch` slotProps cast is gone, `EvidenceList`'s search onChange needs
      no cast, and `EvaluationHistory`'s `getStatusColor` is typed as the MUI
      color union (removing the Chip `as any`).
    - **No regression, no churn** — test-file `as any` mocking is untouched;
      `normaliseStatus` was already deduplicated (Phase 5); Settings sections
      were already split; chart components (ScoreTrend, ControlHeatmap) were
      left alone where splitting would add indirection without clarity.
    - **Tests** — 5 new `getErrorMessage` unit tests; frontend suite
      210 → 215 passing, coverage 77.4% → 77.95%, `tsc --noEmit` clean,
      production build green.
  - **Repository hygiene (Phase 8)**
    - **Legacy desktop packaging path removed** — `frontend/electron-builder.json`
      (Electron 28-era config with `verifyUpdateCodeSignature: false`, msi+nsis
      targets, and a `../installer/nsis-include.nsh` include that no longer
      exists) plus the `frontend` `electron`/`electron:dev`/`electron:build`/
      `electron:package` scripts were deleted; the root `package.json` `build`
      config (Electron 43.4, nsis+portable, `verifyUpdateCodeSignature: true`)
      fully supersedes them. The four orphaned devDeps (`electron@28`,
      `electron-builder@24`, `concurrently`, `wait-on`) were removed and the
      frontend lockfile regenerated (−3,596 lines).
    - **`.env.example` cleaned of phantom variables** — every `VAR=` line is
      now proven to be read by the backend Settings, frontend, docker-compose,
      or `scripts/*.sh`. ~55 unreferenced/obsolete vars removed (rate-limit,
      metrics, cache/queue, session-cookie, SOC 2 auto-collection, backup/DR,
      mock/test-user, docker resource-limit, VITE_* feature-flag groups);
      wrong-named vars renamed to their real Settings fields
      (`PASSWORD_REQUIRE_NUMBERS`→`PASSWORD_REQUIRE_DIGITS`,
      `AWS_EVIDENCE_BUCKET`→`AWS_S3_BUCKET`, `MAX_FILE_SIZE`→`MAX_FILE_SIZE_MB`,
      `LOCAL_STORAGE_PATH`→`EVIDENCE_STORAGE_PATH`, `API_VERSION`/`API_PREFIX`→
      `API_V1_PREFIX`); three real-but-undocumented vars added
      (`RATELIMIT_STORAGE_URI`, `WORKERS`, `LOG_FORMAT`).
    - **Automated hygiene gate** — new `scripts/check-env-example.py` fails CI
      when a `.env.example` / `.env.enterprise.example` variable has no
      reference anywhere in the repository (AST-parses the Settings fields so
      it is dependency-free and immune to local `.env` values); wired into the
      `backend-tests` job. Verified it both accepts the cleaned file and
      rejects an injected phantom.
    - **Stale README fixed** — version badge 3.5.1 → 3.7.0, tests badge
      ~637 → ~934 (339 backend + 380 electron + 215 frontend), the bogus
      `shared/frameworks/└── system/windows.js` tree line replaced with the
      real contents, `services/` comment corrected, and test-count annotations
      updated (unit 296 / integration 35 / e2e 13, frontend ~215).
    - **Verified-but-kept** — `scripts/*.sh` (5) are referenced by
      README/docs/docker-compose; `.env.enterprise.example` vars all resolve to
      docker-compose.enterprise.yml/scripts/Settings; `electron/data/*.yaml`
      is runtime-loaded by `electron/ipc/frameworks.js` (legacy duplicate of
      `shared/frameworks/` — consolidation is a data migration, deferred).
    - **Tests** — full matrix re-run after cleanup: backend 339 passed,
      electron 380 passed, frontend 215 passed + `tsc --noEmit` + production
      build, ruff clean, hygiene gate green.
  - **CI/CD hardening (Phase 9)**
    - **Dependency vulnerabilities fixed** — `npm audit` was failing with 7
      findings in the desktop app (1 critical `shell-quote`, 4 high incl.
      `axios`/`js-yaml`/`fast-uri`) and 24 in the frontend (2 critical via the
      dev toolchain, 14 high). The frontend toolchain was modernized to clear
      them: `vite 5 → 6`, `vitest 1 → 3` (+`@vitest/coverage-v8`), and
      `@typescript-eslint 6 → 7`; `npm audit fix` cleared the rest. Backend
      `boto3`/`botocore` bumped `1.34.0 → 1.43.72`, fixing a vulnerable
      transitive `urllib3 2.0.7`. Both packages now pass
      `npm audit --audit-level=high`; `pip-audit` reports no known
      vulnerabilities for `requirements.txt` and `requirements-test.txt`.
    - **Accepted risk, documented** — `react-router`/`react-router-dom`
      moderate findings remain (open-redirect advisory): the only fix is the
      breaking `6 → 7` migration, out of scope here. The CI audit gate
      (`--audit-level=high`) tolerates moderates and fails on any new
      high/critical advisory.
    - **Coverage restored after toolchain upgrade** — vitest 3's v8 provider
      counts declaration-only files (`*.d.ts`, `api.types.ts`) and entry
      components differently, which dropped measured coverage below the 75%
      gate. Declaration files were excluded (no executable statements),
      `App.tsx` excluded as an e2e-covered entry point (same rationale as
      `main.tsx`), and the Phase 6-flagged `useDashboard` gap was closed with a
      real 16-test hook suite (web + electron mode, error paths, canonical
      score messaging). Coverage: **78.9%** (up from 77.95%).
    - **CI gates added** — `npm audit --audit-level=high` in the frontend and
      Electron jobs; `pip-audit` against both backend requirements files in
      the backend job; a `docker-build` job that builds both production
      Dockerfiles from a clean repo-root context (the exact images
      docker-compose ships); and an SPDX SBOM generated by
      `anchore/sbom-action` and uploaded to the draft release alongside
      `SHA256SUMS.txt`.
    - **Dependabot configured** — `.github/dependabot.yml` covering npm (root +
      frontend), pip (backend), and github-actions, weekly cadence; every PR
      runs the full CI gates (audit + tests + coverage), so a bump that
      reintroduces a high/critical advisory or breaks the build cannot merge.
    - **Least-privilege permissions** — `permissions: {}` now explicit on
      `perf.yml` and the disabled `release.yml` placeholder; `ci.yml` already
      ran read-only by default with `contents: write` scoped only to the three
      release jobs (verified unchanged).
    - **Clean-install verified** — `npm ci` passes for the frontend and the
      root lockfile is consistent (root postinstall needs the VS C++ toolchain
      to rebuild better-sqlite3 for the Electron ABI — a local-only
      limitation; CI runners have it).
    - **Tests** — full matrix green after all changes: backend 339 passed
      (incl. AWS integration with boto3 1.43.72), electron 380 passed,
      frontend 231 passed (16 new) at 78.9% coverage, `tsc --noEmit`, lint,
      production build, ruff, hygiene gate, and both audit gates.

---

## [3.6.0] — 2026-08-14

### Added

- **Full-stack Playwright E2E suite** — `frontend/e2e/fullstack.spec.ts` boots the real FastAPI backend (isolated `e2e_test.db`, rate limiting disabled) alongside the Vite dev server and drives register/login/dashboard/navigation flows through the browser. Previously the Playwright suite only exercised the UI shell against a backend-less dev server. Wired into CI as its own job (gates releases); 9 E2E tests total.
- **Coverage reporting in CI** — backend `pytest-cov` (85% full suite / 78% unit gate, `fail_under=75`) and frontend `@vitest/coverage-v8` (77.4%, threshold 75%) with Codecov upload (backend + frontend flags) and `codecov.yml` gates.
- **API load benchmark** — `backend/scripts/benchmark.py` hits the hot endpoints (login, controls, history, evaluate) serially or with `--concurrency`, reports p50/p95/p99, and exits non-zero past a `--max-p95-ms` ceiling. Scheduled/manual CI job in `.github/workflows/perf.yml`.
- **Observability** — Prometheus `/metrics` endpoint (request counters, latency histogram, app info) with a low-cardinality middleware; `/health` now includes a live DB connectivity probe (`database: ok|unreachable`); `LOG_FORMAT=json` emits structured JSON logs (stdlib-only formatter). 7 new backend tests.
- **Backup & disaster recovery** — `scripts/db-backup.sh` (verified `pg_dump -Fc`, rotation, retention pruning) and `scripts/db-restore.sh` (dry-run mode, idempotent drop/recreate, parallel restore) plus `docs/disaster-recovery.md` runbook with RPO/RTO targets and restore-drill checklist.
- **GDPR (EU) 2016/679 framework** — 38 obligations across the operational chapters (principles, data subject rights, controller/processor duties, international transfers) in **both the web app and the Electron app**. Web: `gdpr_controls.yaml` + loader, evidence map, read-only API (`/api/v1/gdpr/…`) and `/gdpr/evaluate-from-evidence`, 18 new tests. Desktop: `electron/data/gdpr_controls.yaml` (with `evidence_types`), framework browser + local scoring engine, seeded `compliance_frameworks` row (id 4), and frontend selectors (sidebar, browser, score hero/trend, settings). Also fixes a latent desktop bug: the SOC 2-only control-ID allowlist was silently zeroing out ISO 27001/HIPAA (and now GDPR) evaluations — the allowlist now gates SOC 2 only.

### Changed

- **Backend login latency under load fixed (2.4s → ~390ms p95 @ 10 concurrent)** — bcrypt verify/hash are CPU-bound and were running on the async event loop, serializing concurrent logins; they now run in the thread pool via `asyncio.to_thread` (login, register, change/delete-account password checks, password reset).
- **Single source of truth for cross-repo constants** — `VERSION`, `MACHINE_LIMITS`, `FEATURE_GATES`, and tier/level enumerations now live only in `shared/constants.json` and are loaded by the Python, Electron, and React mirrors (previously hand-mirrored across three files — the exact drift that caused the v3.5.1 29-vs-54 control bug). `test_ssot_drift.py` now verifies the mirrors load the JSON. Docker builds switch to repo-root contexts so `shared/` is available in images.
- **Frontend test suite 9+ min → ~30s** — Vitest now pre-bundles the `@mui/icons-material` barrel (esbuild), which previously made every test file transform all ~2,300 icon modules.
- **Fully typed Electron IPC boundary** — `services/electron.ts` (`getElectronAPI()`/`isElectronMode()`) replaces 33 `(window as any).electronAPI` casts; `types/electron.d.ts` now types every IPC method the renderer consumes. This surfaced (and fixed) several real bugs hidden by `any`: evidence items reported status `compliant` unconditionally, and some response-shape assumptions.
- **Removed dead/misleading code** — `mapControlStatus()` (always returned `compliant`), production mock evidence data (`getMockEvidenceItems`), and the unused `requests` dependency. Evidence status now comes from the stored DB column.
- **Tooling cleanup** — `requirements.txt` is now production-only (pytest/cov moved to `requirements-test.txt`; black/isort/flake8 dropped in favour of ruff, matching CI). Fixed all backend deprecation warnings: `HTTP_413_CONTENT_TOO_LARGE`, Alembic `path_separator`, and silenced the library-internal Starlette/httpx2 warning. Backend tests: **325 passed, 0 warnings**.
- **Split monolith files** — `electron/main.js` (819 → ~230 lines; IPC handlers extracted to `electron/ipc/`, 37/37 channels preserved), `backend/app/api/auth.py` (709 → `app/api/auth/` package: session, verification, password, license, helpers, schemas), `Settings.tsx` (~700 → container + `components/settings/` sections), `services/api.ts` (501 → `api.ts` bridge + `api.http.ts` + `api.types.ts`).
- **Wired the orphaned Windows live-query IPC surface** — `get-event-logs`, `get-services`, and `get-firewall-status` were exposed in `preload.js` (as `windowsAPI`) but never registered in the main process. New `electron/ipc/windows.js` implements them with main-process-side allowlist/limit validation and platform guards, backed by single-query methods on `WindowsEvidenceCollector`. All 40 preload channels are now registered (verified by channel-parity test suite); 4 new unit tests.
- **Code-splitting** — route-level `React.lazy` + vendor `manualChunks`: the 829 KB single bundle is now a 63 KB shell with on-demand route chunks (no more chunk-size warning).
- **Docs** — added missing `CONTRIBUTING.md`; updated `SECURITY.md` supported versions (3.x) and stale README test counts; CI's manual `better-sqlite3` rebuild folded into a `pretest:scheduler` hook so `npm run test:scheduler` works out of the box.

---

## [3.5.1] — 2026-08-12

### Fixed

- **SOC 2 control count consistency** — README, desktop tier constants, the web evidence-to-control map, and the remediation scripts now match the actual 54-control framework in `soc2_controls.yaml`. Previously the README and `ALL_CONTROL_IDS` claimed 29 controls, so Pro/Enterprise desktop users were only scored against 29 of 54 controls, and several evidence types mapped to control IDs that no longer exist.
- **Pricing updated in README** to match the website (Pro $149/mo, Enterprise $599/mo).

---

## [3.5.0] — 2026-07-14

### Changed

- **Premium report redesign** — the exported report is now a polished "SOC 2 Readiness Assessment" PDF with a clean, light Apple-style design: a spacious cover with the ComplianceGuard mark and a minimal readiness emblem, an assessment-statement page with a scope summary, methodology, and a plain readiness-vs-attestation disclaimer, and a recomputable SHA-256 report fingerprint for integrity.
- **Auditor-grade control detail** — the report now presents each control in full: its objective, the specific evidence collected against it (with dates), the evidence still required, and prioritized remediation — plus a complete evidence register.
- **Trust Services Criteria** — the report now maps controls to their SOC 2 Trust Services Criteria (Security, Availability, Confidentiality, Processing Integrity, Privacy), lists the criteria in scope, and titles itself from the framework being assessed.
- **System Description** — you can now enter a system description (infrastructure, software, people, data, subservice organizations) in report settings; it renders as a dedicated SOC 2-style section in the report.
- **Remediation ownership** — assign an owner and target date to any control; the report now shows them per control and in a prioritized Remediation Roadmap.
- **Engagement type & period** — choose SOC 2 Type I or Type II with an assessment period in report settings; the report reflects the engagement type, shows the period, and frames evidence for operating-effectiveness readiness.

---

## [3.4.0] — 2026-07-05

### Added

- **Email verification & password reset pages** — the links in verification and password-reset emails now open in-app pages (`#/verify-email`, `#/reset-password`) that complete the action, instead of pointing at a non-functional URL. Both are public (no sign-in required). Email delivery remains opt-in via `EMAIL_ENABLED`.

---

## [3.3.1] — 2026-06-04

### Added

- **macOS download now available** — unsigned DMGs for both Intel (x64) and Apple Silicon (arm64) are now built automatically and attached to each release. Gatekeeper bypass on first launch: `xattr -cr /Applications/ComplianceGuard.app` or right-click → Open. (The macOS app itself shipped in 3.3.0; this release makes it downloadable.)

---

## [3.3.0] — 2026-06-04

### Added

**macOS Support — Windows and Apple Silicon / Intel**
- Native macOS evidence collection across all 8 categories: system info (`sw_vers`, `uname`), security settings (`pwpolicy`, `fdesetup`, `csrutil`), event logs (Unified Log via `log show --style compact`), services (Gatekeeper, auto-update), firewall (`/usr/libexec/ApplicationFirewall/socketfilterfw`), user accounts (`dscl`), network (`ifconfig`, `netstat`), software (`/Applications` + `~/Applications` + `system_profiler`), and file permissions on critical paths.
- Platform-aware dispatcher (`electron/system/collector.js`) — `collectEvidence()` routes to the correct OS collector at runtime; compliance engine and evidence processor require zero changes.
- Full parity with Windows: same 8 evidence bucket keys, same `Promise.allSettled` error isolation, same scoring output. A macOS evaluation produces the same compliance score structure as a Windows evaluation.
- `pwpolicy` empty response stored as `{ warning }` not `{ error }` — FileVault and SIP data in the same bucket remains valid evidence.
- SIP parsed to structured `{ sipStatus: "enabled"|"disabled"|"unknown" }` — never raw text.
- Unsigned DMG distribution (Intel + Apple Silicon) — no Apple Developer Program required. Gatekeeper bypass: `xattr -cr /Applications/ComplianceGuard.app` or right-click → Open.
- macOS Quick Start section added to README with step-by-step Gatekeeper bypass instructions.

**Compliance Score Trend — Track Your Progress Over Time**
- New `ScoreTrend` component on the History page replaces the previous basic bar chart with an Apple-quality analytics view.
- 80px score hero with negative letter-spacing and `tabular-nums` — the current score is the visual centrepiece.
- Pure SVG line chart with **monotone cubic Bézier interpolation** (Fritsch-Carlson algorithm) — guarantees the curve never overshoots and never implies scores that didn't exist. Critical for audit-grade data visualisation.
- Compliance zone bands: "Good (≥85%)", "On Track (≥70%)", "Needs Attention (<70%)" shown as subtle horizontal guide lines matching the app's existing status vocabulary.
- Framework tabs (SOC 2 / ISO 27001 / HIPAA) — switches the chart and evaluation list to the selected framework.
- Hero stat row: overall improvement delta (↑ +N pts since first evaluation) + evaluation count.
- Evaluation table in Apple two-column style — date · score bar · percentage · delta · status — sorted latest-first.
- Empty state when no evaluations: "Run your first evaluation to begin tracking compliance progression over time."
- Loading skeleton while data is fetching.
- `TrendPoint` and `TrendDisplayPoint` types added to `api.ts` with `getScoreTrend(frameworkId)` helper for both Electron (IPC) and web (REST) modes.
- No new backend endpoint — reuses existing `GET /compliance/evaluations/history` and `get-evaluation-history` IPC.
- Apple design tokens throughout: `#f5f5f7` fog canvas, `#1d1d1f` ink, 28px border-radius cards, zero box-shadow, `#34c759`/`#ff9f0a`/`#b64400` for status colours.



**Control Heatmap — See Your Gaps**
- New `ControlHeatmap` component mounted on the Dashboard below ScoreHero — shows all 29 SOC 2 controls as detail rows with score bars, status pills (Pass / Partial / Fail), and category groupings (CC, A, C, PI).
- Filter chips: All / Failing / Partial — instantly narrows the view to actionable controls.
- Failing rows highlighted with a subtle red background; passing rows are neutral. Empty state when no evaluation has been run.
- Pro gate: free-tier users see a locked view with an Upgrade to Pro prompt — same pattern as Evaluation History.
- `ControlResult` type added to `frontend/src/services/api.ts` and `frontend/src/types/electron.d.ts` — `control_results` is now fully typed across both Electron and web modes.
- Web mode: heatmap renders with empty state (per-control data requires a future backend `evaluation_id` addition — deferred to v3.3).

**Remediation Scripts — Fix Your Gaps**
- `electron/processing/remediation-scripts.js` — static map of all 29 SOC 2 controls. Six automatable via PowerShell (CC6.1 Windows Firewall, CC6.2 Password Policy, CC6.3 Audit Policy, CC6.5 Network Firewall Rules, CC7.1 Security Event Log, CC7.2 Defender + Windows Update). Twenty-three guidance-only controls with step-by-step remediation instructions.
- "Fix script" button (blue) on automatable failing controls in Electron mode. "How to fix" button (amber) on all other failing/partial controls. No colorful emojis — clean text labels only.
- Inline accordion expand: evidence gaps list + light-theme script preview + accordion footer with risk metadata ("Reversible · Requires Admin").
- `download-remediation-script` IPC handler writes the chosen script to a user-chosen `.ps1` path via `dialog.showSaveDialog`. Path injection prevented — path comes from the dialog, not renderer input.
- Audit event `remediation_script_downloaded` fires with `{ control_id, file_name }` (basename only — full path never logged; may contain username/machine name). Enterprise-only (gated behind `enterprise_audit_log` feature).
- Post-download re-scan flow: "Downloaded — run the script, then re-scan" + "Re-scan now" button. On successful re-scan, accordion auto-closes and the row transitions to green.
- `RemediationState` lifecycle: `idle → downloaded → rescanning → verified | verification_failed`. State is transient (React component state, not persisted).
- `downloadRemediationScript` typed in `ElectronAPI` interface in `electron.d.ts`.

---

## [3.2.0] — 2026-05-17

Multi-framework scoring (desktop + web), full UI overhaul to premium design quality, multiple backend/frontend features, and **Air-Gapped Enterprise tier**. No breaking changes. Alembic migration adds three Enterprise tables.

### Added

**Enterprise Tier — Air-Gapped Deployment**
- **Enterprise feature gates** — Five new gates (`enterprise_audit_log`, `enterprise_rbac`, `enterprise_pdf_branding`, `enterprise_data_export`, `enterprise_no_telemetry`) added to all three constants mirrors (Python/JS/TS). Free and Pro tiers are completely unaffected — all gates evaluate `false` for non-enterprise licenses.
- **Tamper-evident audit log** — `audit_log` table with SHA-256 hash chain (`prev_hash` + `entry_hash`). Each entry's hash covers all seven fields including score, framework, and user_id — no field can be altered without breaking the chain. `GET /api/v1/enterprise/audit-log/verify` walks the full chain from genesis and returns `{ valid, entries_checked, first_broken_at }`. Append-only at the API layer; Postgres app user is REVOKEd DELETE and UPDATE.
- **Self-audit events** — `evaluation_run`, `evidence_collected`, `enterprise_config_updated`, `role_assigned`, and `export_generated` events are automatically injected at service call sites, so every compliance-relevant action has an audit trail.
- **Custom PDF branding** — Enterprise admins can set a company name, logo (PNG/JPEG only — SVG rejected at both MIME and magic-byte layers, 512 KB cap), and report footer via `PUT /api/v1/enterprise/branding`. The Electron PDF generator reads branding from `enterprise_config` and applies it to HTML reports. Free/Pro output is byte-identical to before.
- **NDJSON streaming data export** — `GET /api/v1/enterprise/export` streams evidence, evaluations, and audit log as newline-delimited JSON (`application/x-ndjson`). Scoped to the authenticated user — no cross-tenant leakage. Electron `export-data` IPC handler saves to a file path chosen via system dialog (no renderer-controlled paths).
- **RBAC (admin + auditor roles)** — Web-only. `GET /api/v1/enterprise/users` lists all users with roles; `PUT /api/v1/enterprise/users/{user_id}/role` assigns `admin` or `auditor`. Last-admin lockout guard prevents demotion when only one admin exists (HTTP 409). First registered user is seeded as admin by the Alembic migration.
- **`require_enterprise` and `require_admin` FastAPI deps** — Single chokepoints for Enterprise and admin-role access. All Enterprise endpoints declare one of these; Free/Pro endpoints never reference them.
- **ENTERPRISE_MODE Sentry guard** — Setting `ENTERPRISE_MODE=true` disables Sentry telemetry at startup. Logged via `logger.info`. Air-gapped deployments never make outbound calls from the application layer.
- **Docker Enterprise deployment bundle** — `docker-compose.enterprise.yml` uses locally loaded image tags (zero Docker Hub pulls at runtime). `scripts/enterprise-bundle.sh` saves all images to tarballs on an internet-connected machine. `scripts/enterprise-install.sh` loads tarballs, bootstraps `.env`, starts services, and waits for health. `scripts/enterprise-update.sh` does a rolling `--force-recreate` with no registry interaction.
- **Hardened Nginx config** (`nginx.enterprise.conf`) — TLS 1.2+, strong ECDHE cipher suite, HSTS, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, server version hidden.
- **Electron Enterprise IPC** — Four new handlers (`get-enterprise-config`, `set-enterprise-config`, `get-audit-log`, `export-data`) with zod schema validation. All payloads validated; the export path comes from the system dialog, never from renderer input. Exposed to the renderer via `preload.js` contextBridge.
- **`useEnterpriseFeature(gate)` React hook** — Reads from `LicenseContext` and `FEATURE_GATES`. Returns `false` for Free/Pro; Enterprise UI components simply do not render. No conditional logic added to existing components.
- **`EnterprisePanel` Settings component** — Rendered below the License section when tier is `enterprise`. Contains four sub-sections: Branding (company name + report footer), Audit Log (paginated read-only table), Users & Roles (web only), and Data Export. Invisible to Free and Pro users.
- **ENTERPRISE chip** — License section in Settings now shows an indigo `ENTERPRISE` chip alongside `PRO` and `FREE`.
- **Alembic migration `3cef531bbe2e`** — Creates `audit_log`, `enterprise_config`, and `user_roles` tables. Seeds first admin from earliest-created user. Revokes DELETE/UPDATE on `audit_log` for Postgres. Fully idempotent on SQLite (test environments).

**UI Overhaul — Premium Design System**
- **Global design system rewrite** (`theme.ts`) — Precise Inter typography scale (h4–overline), full light/dark palettes using Slate/Indigo tokens (text `#0F172A`/`#E2E8F0`, paper `#FFFFFF`/`#1C1F2E`, divider `#E2E8F0`/`rgba(255,255,255,0.08)`), and component overrides for MuiPaper (flat border, no shadow in light mode), MuiButton (gradient contained, consistent 34px height), MuiChip, MuiOutlinedInput, and MuiDivider.
- **Topbar polish** — Gradient logo box with Apple-style inset highlight, breathing PRO badge glow animation (3s heartbeat via Framer Motion), indigo/violet user avatar gradient, frosted glass topbar with a 1px shadow strip to separate it from content.
- **Global navigation** — `ContextSidebar` now has a permanent Navigation section (Dashboard / History / Cloud / Frameworks / Settings with MUI icons) always visible on every route. Framer Motion `layoutId="sidebar-active-bg"` creates a sliding active pill that animates smoothly between routes. Sidebar background is now differentiated (`#F1F5F9` light / `#13161F` dark) from the main content area. Version stamp at the bottom.
- **Section label style** — Sidebar section labels use 0.58rem, 1.8px letter-spacing, uppercase, `text.disabled` — exact Apple sidebar label treatment.
- **Dashboard header** — Title shortened to "Dashboard" (app name is already in Topbar). Button row restructured into three visual clusters: ghost Refresh / outlined ButtonGroup (Upload · Evaluate · Export PDF) / contained primary Collect Evidence.
- **ScoreHero** — Score number enlarged to 5rem / 800 weight / `-3px` letter-spacing. Color animates via Framer Motion `animate={{ color }}` from neutral → green/amber/red as the count-up spring settles (0.6s easeOut). Empty state replaced with a purposeful dashed-border call-to-action. Blue `borderTop: 3px solid primary.main` accent stripe anchors the card visually.
- **CollectionSummary** — Dot-grid texture in light mode via CSS `::before` pseudo-element. Metric numbers at 2.2rem / tight tracking. Metric labels use ALL-CAPS, 0.65rem, 0.8px letter-spacing — Apple/Linear small stat style. Last collection timestamp whispers at `text.disabled`.
- **Framework mini-cards** — Consistent `borderLeft: 3px solid` (transparent inactive, primary active) to prevent layout shift. Active card tinted with `rgba(37,99,235,0.04)`.
- **PageTransition** — Tuned to 0.14s with cubic-bezier `[0.25, 0.1, 0.25, 1]` (CSS `ease`) for instant feel on entry.
- **MotionCard** — Hover lift reduced from `-2px` to `-1px`, spring tuned to stiffness 400 / damping 30 for tighter feel.
- **EvidenceList** — Row padding tightened to `py: 0.875`. Staggered entry capped at 8 items (max 0.24s delay) so long lists don't animate fully.
- **EvaluationHistory** — Left border timeline accent (`borderLeft: 2px solid divider`) on each entry. Trend icons scale in on mount via `motion.div`.
- **FrameworkBrowser** — Tab indicator thinned to 2px with border-radius via `slotProps.indicator`. AccordionSummary gets `borderRadius: 6px`.
- **Settings** — All section headers use overline typography style (0.6rem, 1.6px letter-spacing, 700 weight, `text.disabled`, uppercase) matching the sidebar section labels — coherent visual language. License key input uses `fontSize: '0.8rem'` monospace.
- 2 new ContextSidebar tests (global nav items always visible, cloud context section). Total: **~458**.

### Fixed (UI)
- **Duplicate framework selector** — Removed the `ToggleButtonGroup` (SOC 2 / ISO 27001 / HIPAA tabs) from `Dashboard.tsx`. Framework selection now lives exclusively in the sidebar URL-param flow, eliminating the two-control redundancy.
- **Dashboard tests** — Rewrote `Dashboard.test.tsx` to reflect URL-param framework sync instead of ToggleButton clicks.
- **ScoreHero empty state** — Replaced `--` placeholder with a purposeful dashed-border empty state message.

**Auth**
- **`GET /api/v1/auth/me`** — Returns the authenticated user's profile. Useful for frontends that need to re-hydrate user state without re-logging in.
- **`POST /api/v1/auth/resend-verification`** — Issues a fresh email verification token and re-sends the verification email. Rate-limited to 3/minute. Returns 400 if the email is already verified.
- **`PATCH /api/v1/auth/profile`** — Update `first_name` and/or `last_name`. Only provided (non-None) fields are written. Rate-limited to 10/minute. Returns `UserResponse`.
- **`DELETE /api/v1/auth/account`** — Permanently hard-deletes the authenticated user's account and all associated data (GDPR Article 17). Requires password confirmation. Cascades through control assessments → evaluations → evidence → machines → AWS credentials → refresh tokens → user in FK-safe order. Rate-limited to 3/minute.

**Evidence**
- **Evidence search and status filter** — `GET /api/v1/evidence/items` now accepts optional `?status=` (exact match) and `?search=` (case-insensitive substring on `evidence_type`) query params. Frontend `getEvidenceItems(status?, search?)` forwards the params automatically.
- **`GET /api/v1/evidence/items/{id}/controls`** — Returns the SOC 2 controls an evidence item contributes to, with base scores, using the shared `EVIDENCE_CONTROL_MAP`. Returns `{}` for unmapped types (e.g. `manual_upload`).

**Compliance**
- **Web-mode evaluation** — New `POST /api/v1/compliance/evaluate-from-evidence` endpoint auto-builds scored evidence data from the user's stored evidence items via `EVIDENCE_CONTROL_MAP`, runs the standard evaluation, and persists the result. Frontend `evaluateComplianceWeb()` calls this endpoint; `useDashboard.handleEvaluateCompliance` now works in both Electron and web mode.

**Frameworks**
- **ISO 27001:2013** — `iso27001_controls.yaml` (47 controls, all 14 Annex A domains A.5–A.18) + `ISO27001Framework` loader + read-only API at `/api/v1/iso27001`.
- **HIPAA Security Rule** — `hipaa_controls.yaml` (47 safeguards, all five 45 CFR Part 164 sections: 164.308–164.316) + `HIPAAFramework` loader + read-only API at `/api/v1/hipaa`. Includes `specification_type` (required/addressable) on every control.

**Deployment**
- **Railway one-click deploy** — `railway.toml` at repo root. README deploy button points to the template URL.

**Electron — Framework Reference Browser**
- **Browse Frameworks tab** — New read-only reference library in the Electron desktop app. Three-tab view (SOC 2 / ISO 27001 / HIPAA) with live search, risk-level filter, and controls grouped by category in collapsible accordions. Expands each control to show description, objective, implementation guidance, and (for HIPAA) specification type badge.
- **YAML bundled with desktop app** — `electron/data/` ships the three control YAML files independently of the backend, so the desktop app works fully offline.
- **IPC bridge** — `get-framework-controls` handler in the main process lazy-loads and caches each framework on first request. Strips `evidence_mapping` and defaults `risk_level` to `medium` at the boundary.

**UI Polish — Sub-project 3: Micro-interactions**
- **MotionCard** — drop-in `Card` replacement with hover lift (`y: -2px`, subtle shadow spring).
- **MotionButton** — drop-in `Button` replacement with scale press/hover spring (`scale: 1.02` hover, `0.97` tap).
- **Staggered list entry** — Evidence rows and Framework Browser accordions animate in with 40–50ms stagger on mount.
- 4 new frontend tests. Total: **~456**.

**UI Polish — Sub-project 2: Score Hero + Skeleton Loading**
- **ScoreHero card** — animated count-up score (Framer Motion spring), status badge (GOOD STANDING / ON TRACK / NEEDS ATTENTION), and three framework mini-cards for quick switching.
- **Skeleton loading** — MUI Skeleton shimmer replaces all spinners and text placeholders in Dashboard, EvidenceList, and CollectionSummary.
- 5 new frontend tests. Total: **~452**.

**UI Polish — Sub-project 1: Design Foundation + Hybrid Layout**
- **Dual theme system** — Clean Enterprise light mode and Dark Professional dark mode, switching via system preference or manual toggle (persisted to localStorage). Inter font throughout.
- **Hybrid layout shell** — 44px sticky frosted-glass topbar (logo, dark mode toggle, tier chip) + 200px context-aware sidebar that shows different nav groups per route.
- **Page transitions** — Framer Motion `opacity + y` fade on every route change (0.18s, non-distracting).
- **Framework sidebar nav** — Clicking SOC 2 / ISO 27001 / HIPAA in the sidebar sets `?fw=` URL param, synced into Dashboard's framework picker.
- 12 new frontend Vitest tests. Total: **~447**.

**Web Mode — ISO 27001 & HIPAA Scoring**
- **`POST /api/v1/iso27001/evaluate-from-evidence`** — auto-scores ISO 27001:2013 compliance from the user's stored evidence items via a 14-type evidence-to-control map. Persists result to `compliance_evaluations` with `framework_id="iso27001_v2013"`.
- **`POST /api/v1/hipaa/evaluate-from-evidence`** — same for HIPAA Security Rule (`framework_id="hipaa_security_rule"`).
- **`evaluateComplianceWeb(frameworkId)`** — frontend now routes to the correct endpoint based on the selected framework; `framework_name` in the result is also dynamic.
- Shared `score_from_map` + `derive_overall` helpers in `backend/app/core/framework_scoring.py` — reused by both new endpoints.
- 16 new tests (10 backend unit + 6 map validation). Total: **~435**.

**Electron — Multi-Framework Scoring**
- **ISO 27001 and HIPAA scoring in the desktop app** — The compliance engine now evaluates against all three frameworks (SOC 2, ISO 27001:2013, HIPAA Security Rule). Previously it silently scored SOC 2 controls regardless of which framework was requested.
- **Framework picker on the Dashboard** — A SOC 2 / ISO 27001 / HIPAA toggle sits above the compliance score card. Select a framework and click Evaluate to score it. Evidence collected in a single Windows pass contributes to all three frameworks automatically.
- **YAML as single source of truth** — All three control YAML files now carry `evidence_types` arrays, making them the authoritative input for both the read-only Framework Browser and the scoring engine. No duplicate control definitions in JS.
- **ISO 27001 and HIPAA framework rows** seeded into the local SQLite database automatically on first launch (idempotent, safe on existing databases).
- 24 new tests (13 engine unit + 6 sqlite unit + 5 Dashboard UI). Total: **404**.

**Electron — Scheduled Automatic Evidence Collection**
- **Automatic Collection** — Evidence collection now runs on a user-configured Daily or Weekly schedule while the desktop app is open. Collection sweeps all three frameworks (SOC 2, ISO 27001, HIPAA) in one pass.
- **Power-resume handling** — A `powerMonitor.resume` hook fires an immediate check when the machine wakes from sleep, preventing missed runs on laptops.
- **Tray notifications** — Success and failure both notify via the system tray. Success shows evidence count; failure shows the error message.
- **Settings UI** — New "Automatic Collection" section in Settings: enable/disable toggle, frequency (Daily/Weekly), time-of-day picker, last run status, and "Run Now" button.

- 22 new backend tests + 15 new tests (5 frontend Settings + 10 scheduler unit). Total: **231 backend** (197 unit + 26 integration + 8 e2e) + 134 frontend Vitest + 10 scheduler unit + 5 Playwright = **380 total**.

### Changed
- **`EVIDENCE_CONTROL_MAP` extracted** to `backend/app/core/evidence_mapping.py` — shared by both `compliance.py` and `evidence.py` without circular imports.

### Fixed
- **Auth API routing** — Seven call sites in `AuthContext.tsx`, `api.ts`, and `cloud-sync.js` used pre-3.1.0 `/api/auth/*` paths; corrected to `/api/v1/auth/*`.
- **Naive datetime in compliance service** — Four `datetime.now()` calls replaced with `datetime.now(timezone.utc)` in `compliance_service.py`; three corresponding test assertions updated.
- **App footer version** — Hardcoded `v3.0.0` in `App.tsx` replaced with `v{VERSION}` from `constants.ts`.

---

## [3.1.0]

Security hardening and architecture completion release. Closes all residual
production blockers identified after 3.0.0. No breaking changes.

### Added
- **Refresh token cleanup background task** — FastAPI lifespan now spawns an
  async task that runs hourly and deletes expired rows from `refresh_tokens`.
  Prevents unbounded table growth without requiring a separate cron job or
  database trigger.
- **Rate-limit Redis connectivity check at startup** — If `RATELIMIT_STORAGE_URI`
  is configured, the lifespan handler pings the backend before accepting traffic.
  Unreachable URI logs `ERROR` (with credentials stripped) instead of silently
  falling back to in-memory counters.
- **Evidence upload security tests** — New `tests/unit/test_evidence_security.py`
  covers: disallowed extension → 415, oversized streaming upload → 413,
  path-traversal `storage_path` → 404, missing file in storage root → 404.
- **SSOT version drift CI check** — `tests/unit/test_ssot_drift.py` asserts
  that `backend/app/core/constants.py`, `frontend/src/constants.ts`, and
  `electron/licensing/tier-constants.js` all carry identical `VERSION` strings.
  Fails loudly if someone bumps only one file.
- **react-query full integration** — `useDashboard` hook migrated from manual
  `useEffect`/`setState` fetching to `useQuery` (`staleTime: 30 s`,
  `refetchOnWindowFocus: true`). Mutations call
  `queryClient.invalidateQueries({ queryKey: ['dashboard'] })` so the cache
  invalidates automatically after evidence collection or compliance evaluation.
  Previously `QueryClientProvider` was wired but unused; it is now the actual
  data layer for the Dashboard.

### Changed
- **Routing** — All API routers now define only resource-level paths
  (`/auth`, `/evidence`, `/compliance`, `/machines`, `/aws-credentials`).
  The shared `/api/v1` prefix is applied exclusively in `main.py`. Auth
  moved from `/api/auth` → `/api/v1/auth` for consistency.
- **Dependency injection** — `soc2_framework` / `compliance_service`
  module-level singletons in `compliance.py` replaced with FastAPI `Depends`
  functions. Framework stays a read-only singleton; service is created fresh
  per request, eliminating cross-request in-memory cache leakage risk.
- **SOC2 controls** — Hardcoded 1 200-line Python constructor replaced by
  `soc2_controls.yaml`. Content changes (add/remove/edit a control) no longer
  require a Python deployment.
- **Dashboard decomposition** — `Dashboard.tsx` (506 lines) split into
  `useDashboard.ts` (hook), `DashboardHeader.tsx`, and `CollectionSummary.tsx`.
- **Frontend routing** — `useState<Page>` replaced by `react-router-dom`
  `HashRouter` + `Routes`/`Route` (works for both Electron `file://` and web).
- **Version string** — `Settings.tsx` footer now reads `VERSION` from
  `constants.ts` instead of the hardcoded `'2.9.0'` literal.

### Fixed
- **Email verification enforcement** — `get_current_user` now raises HTTP 403
  for unverified accounts. `get_current_user_unverified` added for
  verification-flow endpoints (`/verification-status`).
- **Refresh token revocation** — `POST /api/v1/auth/logout` marks the supplied
  refresh token's jti revoked in `refresh_tokens`; `/refresh` validates the jti
  against the DB before issuing a new access token. Stolen tokens can no longer
  be used after logout.
- **Streaming upload** — File extension checked before reading; content read in
  1 MB chunks with early abort on size exceeded. Previously the entire file was
  buffered before the size check, creating an OOM risk for large uploads.
- **N+1 query** — `selectinload(EvidenceCollection.items)` added to the
  `get_collection_status` query.
- **Log path sanitisation** — Upload and download handlers log
  `os.path.basename(stored_path)` instead of the full host path.
- **Stale TODO** — `api/__init__.py` "Task 2" stub comment removed.

### Security
- `refresh_tokens` table: every issued token now has a DB record keyed by JTI.
  `POST /api/v1/auth/logout` revokes it; `/refresh` rejects revoked/expired JTIs.
- Email verification enforced on all authenticated endpoints.
- Streaming upload rejects disallowed extensions and oversized files without
  loading the complete payload into memory.
- Path-traversal guard on evidence download now covered by automated tests.
- Rate-limit Redis backend connectivity validated at boot.

---

## [3.0.0]

Major hardening release. Lifts the codebase by closing the long-tail of security, correctness, and scaling issues that
would have caused incidents at SaaS scale. Contains breaking changes — see
**Upgrade notes** below before deploying.

### Added
- **Filesystem-backed evidence uploads** — Manual uploads now write to
  `EVIDENCE_STORAGE_PATH` (default `./storage`). The DB stores a path only,
  not the bytes. New endpoint `GET /api/v1/evidence/items/{id}/download`
  streams the file back with a path-traversal guard.
- **HTTPS-ready nginx config** — `nginx.conf` ships HTTPS on port 443
  (SSL certs via mounted `./ssl/`), HTTP → HTTPS redirect, HSTS, a locked-
  down Content-Security-Policy, `Permissions-Policy`, and 404 responses for
  `/docs`, `/redoc`, and `/openapi.json`. `nginx.dev.conf` +
  `docker-compose.dev.yml` keep HTTP-only local dev frictionless.
- **SSOT for cross-repo constants** — `backend/app/core/constants.py`,
  `frontend/src/constants.ts`, and `electron/licensing/tier-constants.js`
  all carry `VERSION`, `VALID_LICENSE_TIERS`, `VALID_COMPLIANCE_LEVELS`,
  `MACHINE_LIMITS`, and `FEATURE_GATES` with cross-pointer headers.
- **Enriched `/health`** — Now returns `git_sha` and `started_at` alongside
  the version string, so oncall can map an incident to a specific deploy.
- **`GET /api/v1/machines` pagination** — `?limit=` (default 50, max 200)
  and `?offset=` query params.
- **CHECK constraints** — `users.license_tier` locked to
  `{free, pro, enterprise}` and `machines.compliance_level` locked to
  `{NULL, compliant, at_risk, critical}` at the DB level.
- **Rate limits on auth + credential endpoints** — `/forgot-password`
  (3/min), `/reset-password` (5/min), and every AWS-credential endpoint
  now carry slowapi limits.
- **Domain-separated credential encryption key** — Fernet key derived from
  `SECRET_KEY` via HKDF-SHA256 with label
  `complianceguard:credential-encryption:v1`. Legacy SHA-256 derivation
  retained as a read-only fallback so pre-3.0 rows still decrypt.
- **Multi-worker rate-limit backend** — `RATELIMIT_STORAGE_URI` env var is
  honoured (e.g. `redis://host:6379/0`). Starting under `WORKERS>1` without
  a shared backend logs a WARNING.
- **Ruff lint step in CI** — New `pyproject.toml` with the CI rule set;
  `backend-tests` now runs `ruff check app` before pytest.
- **Pip caching + release-job `build` dependency** — CI's release job was
  able to ship even when the frontend build broke; it now waits on `build`.
- **Alembic migrations `7a1c4f9b2d08` and `8b2e7c1d5a19`** — data-model
  hardening (CHECKs, `Machine.updated_at`, nullable
  `ComplianceFramework.company_id`) and index on
  `evidence_collections.user_id`.

### Changed — breaking
- **Hardcoded docker-compose fallbacks removed.** `SECRET_KEY` and
  `DB_PASSWORD` no longer have silent defaults. An unset value aborts the
  stack at boot with a readable error. Existing deployments relying on the
  published demo values will fail fast — set real values in `.env` before
  upgrading.
- **Manual evidence storage format changed.** Uploads are now written to
  the filesystem; `data.content_base64` on `EvidenceItem` is gone. Any
  automation that reached into that column must switch to the new
  `GET /api/v1/evidence/items/{id}/download` endpoint. (If you have
  existing base64 rows, write a one-time script to extract and rewrite
  them — see `backend/app/api/evidence.py` for the new shape.)
- **`GET /api/v1/machines` is paginated by default.** Old callers that
  assumed an unbounded list now receive at most 50 machines. Pass
  `?limit=200&offset=…` if you need more.
- **Electron `cloudConnect` sends `application/x-www-form-urlencoded`.**
  Fixes silent 422 on every sign-in in ≤2.9.0. No action required — this
  was simply broken before.
- **`fleet_stats` and `get_machines` no longer load the full machines
  table into Python.** Same API shape; only the query plan changed.

### Fixed
- **Grace-period lockout.** `electron/licensing/license-crypto.js` now
  returns `valid: true` during the 7-day renewal grace window. Paid
  desktop users were previously kicked off on the day of expiry.
- **`datetime.utcnow()` deprecation.** Replaced with
  `datetime.now(timezone.utc)` in all production code.
- **Module-load side effects on tests.** `run_migrations()` now runs from
  the FastAPI lifespan handler, so importing `app.main` in tests does not
  hit the DB.
- **Unbounded in-memory eval cache.** `ComplianceService.evaluations` is
  now a `collections.OrderedDict` capped at 100 entries (FIFO).
- **Mutating a Pydantic v2 model post-construction.** `Settings`
  environment overrides are now applied via `@model_validator(mode="after")`
  instead of a module-level `setattr` loop.
- **`SECRET_KEY` captured at module import.** JWT helpers now resolve the
  key lazily, so pytest env-var overrides are honoured.
- **`pydantic.v1.ConfigDict` import** in `config.py` removed; three
  `class Config:` blocks migrated to `ConfigDict(...)`.
- **Cloud-sync plaintext fallback.** `secure-storage.js` fallback path now
  AES-256-GCM-encrypts values with a machine-derived key and logs a loud
  warning, instead of storing plaintext. `decryptString` throws a
  descriptive error on failure instead of returning an empty string.
- **Windows evidence collection sequential loop.** Ten `exec` calls now
  run concurrently via `Promise.allSettled`, each with a 30s default
  timeout. Fixed a pre-existing `log` variable shadow in `collectEventLogs`.
- **Web-mode license activation.** `LicenseContext.activateLicense` now
  calls `POST /api/auth/activate-license` instead of returning
  "Requires desktop app".
- **Release CI gap.** `release` job now `needs: [..., build]`.

### Security
- **CSRF invariant documented.** `backend/app/api/auth.py` now carries a
  top-of-file comment spelling out that auth state rides in the
  `Authorization` header only — the API is CSRF-safe as long as no
  cookie-based auth path is ever introduced without explicit CSRF
  protection.

### Upgrade notes
1. Set `SECRET_KEY` and `DB_PASSWORD` in your `.env` (generate with
   `openssl rand -hex 32` for the former). The stack will refuse to start
   otherwise.
2. Provide TLS certificates at `./ssl/cert.pem` and `./ssl/key.pem` for the
   production `nginx` service, or run the dev stack via
   `docker-compose -f docker-compose.yml -f docker-compose.dev.yml up`.
3. If you run `uvicorn` with `WORKERS>1`, set
   `RATELIMIT_STORAGE_URI=redis://…` — otherwise rate limits silently
   multiply by worker count.
4. Expose `GIT_SHA` (usually via CI) in your deploy env to get meaningful
   `git_sha` values in `/health`.
5. Run Alembic: `alembic upgrade head` applies `7a1c4f9b2d08` and
   `8b2e7c1d5a19`. Existing rows whose `license_tier` is outside
   `{free, pro, enterprise}` — or `compliance_level` outside
   `{compliant, at_risk, critical}` — will fail the new CHECK. Fix the
   data first.

### Developer experience
- Backend test DB now runs Alembic migrations (via `create_test_database`
  → `alembic upgrade head`) instead of `Base.metadata.create_all`. New
  migrations are exercised by every pytest run.
- `requirements.txt` and `requirements-test.txt` ranges relaxed so Python
  3.13 contributors don't need a Rust toolchain.
- `frontend/src/types/electron.d.ts` replaces the `(window as any)` casts
  in `LicenseContext` with a typed surface.

---

## [2.9.0]

### Added
- **Cloud Dashboard** — Pro/Enterprise web page showing fleet overview (total machines, compliant, at risk, critical, avg score) and per-machine table with hostname, score, last sync time, and status badge; stale machines (no sync in 7+ days) flagged with a warning
- **Machine sync API** — `POST /api/v1/machines/sync` for Electron apps to register and update machine compliance snapshots; enforces tier limits (Free=1, Pro=10, Enterprise=unlimited)
- **Fleet stats API** — `GET /api/v1/machines/fleet-stats` and `GET /api/v1/machines` (both Pro-gated)
- **Sync to Cloud button** — Electron Dashboard gains a "Sync to Cloud" button when cloud sync is configured, posting current score, compliance level, and evidence count to the web server
- **Cloud Sync settings** — New section in Electron Settings for entering server URL and credentials; JWT tokens stored in SQLite
- **Machine model** — New `machines` table with Alembic migration (`2b7e3f4a9c1d`)
- 17 new tests (11 backend + 6 frontend) — total now 311

### Changed
- Version bumped to 2.9.0
- README: cloud dashboard promoted from "Coming soon" to ✅ in pricing table; limitations and FAQ updated; roadmap updated; test count updated to 311

---

## [2.8.0]

### Added
- **Email delivery** — `app/core/email.py` with `send_verification_email` and `send_password_reset_email` using `aiosmtplib`; SMTP configured via `SMTP_*` env vars; silent no-op when `EMAIL_ENABLED=false` (default); verification and reset links use configurable `APP_BASE_URL`
- **JWT refresh tokens** — `create_refresh_token` / `verify_refresh_token` in `app/core/auth.py`; `POST /api/auth/refresh` exchanges a 7-day refresh token for a new access token; login and register responses now include `refresh_token`
- **Frontend auto-refresh** — `api.ts` response interceptor retries 401 requests after refreshing the access token; parallel 401s are queued and replayed with the new token; failed refresh rejects all queued requests and clears auth state
- **Web mode license enforcement** — `app/core/license.py` ports Ed25519 signature verification from `electron/licensing/license-crypto.js` to Python (`cryptography` library); `User` model gains `license_tier` (default `"free"`) and `license_key` columns; `require_pro` FastAPI dependency returns HTTP 402 for free-tier users
- **License endpoints** — `POST /api/auth/activate-license` verifies key signature, validates license email matches the authenticated user, and stores the tier; `GET /api/auth/license-info` decodes the stored key for live expiry/grace-period data
- **Pro-gated compliance endpoints** — `/evaluations/history`, `/evaluations/{id}/control-assessments`, `/evaluations/{id}/report`, and `/controls/{id}/trend` now require `require_pro`
- **Sentry error monitoring** — `sentry-sdk[fastapi]` integrated in backend (FastAPI + SQLAlchemy integrations, `send_default_pii=False`); `@sentry/react` with `browserTracingIntegration` integrated in frontend; both are silent no-ops when `SENTRY_DSN` / `VITE_SENTRY_DSN` are unset
- **Alembic migration** — Adds `license_tier` (server_default `"free"`) and `license_key` to the `users` table

### Fixed
- **CORS hardcoded** — `main.py` now reads `allow_origins` from `settings.cors_origins` instead of a hardcoded list; `docker-compose.yml` updated to `CORS_ORIGINS`; `.env.example` updated to JSON array format required by pydantic-settings v2
- **PDF render timing** — Electron `export-pdf-report` handler replaces `setTimeout(1000)` with `did-finish-load` event; `reportWindow.destroy()` called on `did-fail-load` to prevent resource leak
- **SMTP failures silenced** — Email send errors are caught and logged in the auth endpoints; registration and password reset succeed even when SMTP is unavailable
- **Pending request hang** — `api.ts` interceptor now stores both `onSuccess` and `onFailure` callbacks per queued request; on refresh failure all queued requests are properly rejected instead of hanging indefinitely
- **License sharing** — `activate-license` endpoint validates the license `email` field matches the authenticated user's email before activating
- **`get_license_info` stale data** — Endpoint now calls `verify_license_key` on the stored key to return live expiry and grace-period data

### Changed
- New dependencies: `aiosmtplib>=3.0.0`, `cryptography>=42.0.0`, `sentry-sdk[fastapi]>=2.0.0` in `backend/requirements.txt`; `@sentry/react` in frontend
- New env vars: `APP_BASE_URL`, `SMTP_HOST/PORT/USER/PASSWORD/FROM_EMAIL/FROM_NAME/TLS/SSL`, `EMAIL_ENABLED`, `CORS_ORIGINS` (JSON array), `SENTRY_DSN`, `SENTRY_TRACES_SAMPLE_RATE`, `VITE_SENTRY_DSN` — all documented in `.env.example`
- Test count: **175 backend + 114 frontend unit + 5 frontend e2e = 294 tests**

---

## [2.3.1]

### Fixed
- **Password validation deduplication** — Extracted shared `validate_password_strength()` helper in `auth.py`; removes duplicated 10-line validation block from both `register` and `reset_password` endpoints
- **timezone.utc in compliance health** — `compliance_health_check()` now uses `datetime.now(timezone.utc)` consistently with the rest of the backend; eliminates naive datetime in the one place it was missed
- **execSync → async** — All `execSync` calls in `electron/system/windows.js` replaced with `promisify(exec)`; evidence collection no longer blocks the Electron main thread during collection

### Added
- **test_compliance_service.py** — 49 unit tests covering `ComplianceService` evaluate logic, scoring, status determination, compliance level, recommendations, risk assessment, next review date, trend, and report export
- **test_auth_helpers.py** — 29 unit tests covering `validate_password_strength`, register edge cases, email verification flow, and full forgot/reset password cycle
- **test_models.py** — 22 unit tests covering `EvidenceCollection`, `EvidenceItem`, `ComplianceEvaluationRecord`, and `ControlAssessmentRecord` model creation, defaults, JSON fields, and cascade deletes

### Changed
- **e2e tests wired into CI** — `tests/e2e/` now runs in the `backend-tests` CI job via `--run-e2e` flag
- **UpgradePrompt.test.tsx** — 14 tests covering rendering (open/closed), feature name display, button interactions, onGoToSettings callback, and missing prop safety
- **EvidenceUpload.test.tsx** — 22 tests covering rendering, upload mode toggle, validation, field interactions, file picker in electron mode, and file auto-fill behaviour
- **EvaluationHistory.test.tsx** — 8 tests covering free tier upgrade prompt, onNavigate callback, electron mode, and no-crash rendering
- Total test count: **142 backend + 119 frontend unit + 5 frontend e2e = 266 tests**

---

## [2.3.0]

### Added
- **Email verification** — Registration generates a verification token; `/verify-email` endpoint validates it; `/verification-status` checks current state
- **Password reset flow** — `/forgot-password` generates a 1-hour reset token; `/reset-password` validates token, expiry, and password complexity; returns 200 on nonexistent email to prevent user enumeration
- **Playwright e2e tests** — 5 tests covering login page rendering, tab switching, invalid login error display, tagline, and logo; `npm run test:e2e` script
- **Alembic migration** — New migration for `is_verified`, `verification_token`, `reset_token`, `reset_token_expires` on users table

### Fixed
- **datetime deprecation** — Replaced all `datetime.utcnow()` with `datetime.now(timezone.utc)` across backend (auth, evidence collector, AWS integration); eliminates Python 3.12 deprecation warnings

### Changed
- Total test count: **34 backend + 37 frontend + 5 e2e = 76 tests**

---

## [2.2.0]

### Added
- **Password complexity enforcement** — Register endpoint validates min 8 chars, uppercase, lowercase, digit, and special character per app config
- **Rate limiting** — Login capped at 5 req/min, register at 3 req/min per IP via slowapi; auto-disabled in test environment
- **Compliance evaluation persistence** — New `ComplianceEvaluationRecord` and `ControlAssessmentRecord` models; evaluate and history endpoints now read/write to DB instead of in-memory dict
- **Nginx reverse proxy** — `nginx.conf` with security headers (X-Frame-Options, X-Content-Type-Options, XSS), rate limiting zone, and SSL-ready config; uncommented in docker-compose
- **LoginPage tests** — 6 Vitest tests covering form rendering, tab switching, error display, and tagline
- **Weak password test** — Integration test verifying short/simple passwords are rejected
- **Alembic evaluation migration** — Auto-generated migration for compliance_evaluations and control_assessments tables

### Changed
- App startup runs `alembic upgrade head` instead of `Base.metadata.create_all` (fallback for tests without alembic.ini)
- Compliance evaluate and history endpoints now require JWT auth
- App version bumped to `2.1.0` in FastAPI metadata
- Total test count: **29 backend + 37 frontend = 66 tests**

---

## [2.1.0]

### Added
- **Login / Register UI** — Tabbed auth page for web mode with email + password; Electron mode skips login
- **AuthContext** — React context managing JWT token, user state, login/register/logout across the app
- **Logout button** — AppBar shows sign-out icon with user email on hover
- **Evidence persistence** — `EvidenceCollection` and `EvidenceItem` SQLAlchemy models; evidence endpoints now write to and read from the database
- **Evidence list endpoints** — New `/evidence/items` and `/evidence/collections` endpoints with pagination
- **Alembic migrations** — Initialized with auto-generated initial migration covering all 5 tables (users, companies, compliance_frameworks, evidence_collections, evidence_items)
- **API integration tests** — 14 tests covering full auth flow, evidence CRUD, compliance endpoints, and health checks
- **Shared auth dependency** — `deps.py` with `get_current_user` using real JWT verification + DB user lookup

### Fixed
- **Backend auth** — Replaced fake `get_current_user` (accepted any bearer token) with proper JWT verification
- **Evidence collect crash** — Fixed `**None` dict unpacking when AWS credentials not provided
- **Docker Compose paths** — Changed `./complianceguard/backend` → `./backend` to work from repo root
- **Backend Dockerfile** — Updated to Python 3.12, fixed `migrations/` copy path, added `curl` for healthcheck
- **Frontend Dockerfile** — Updated to Node 20 to match CI
- **conftest.py** — Removed duplicate `pytest_configure` and `pytest_collection_modifyitems`
- **Auth API tests** — Rewrote with proper `dependency_overrides` and in-memory SQLite instead of broken mocks
- **bcrypt compatibility** — Pinned `bcrypt==4.0.1` to fix `passlib` AttributeError on CI

### Changed
- Backend CI now runs both unit tests and integration tests
- Evidence summary endpoint returns real aggregated data from user's collections
- Health endpoint returns real timestamp and version `2.0.0`
- CORS origins include `localhost:3000` for Docker mode
- `Base.metadata.create_all` called on startup to auto-create tables

---

## [2.0.1]

### Fixed
- **CI pipeline** — Added missing `vite-env.d.ts` type reference that caused `import.meta.env` TypeScript error on CI
- **TypeScript errors** — Fixed `Page` type mismatch on `onNavigate` props in App.tsx, removed unused `tier` variable in ComplianceScore
- **Test alignment** — Updated ComplianceScore test to match free-tier gating behavior (upgrade prompt instead of category breakdown)

### Changed
- README rewritten to reflect dual-mode architecture (Desktop + Web/Docker), updated file tree, architecture diagram, and roadmap

---

## [2.0.0]

### Added
- **Pro tier licensing system** — Ed25519 signed license keys, offline verification, no server dependency
- **License key management UI** — Activate/deactivate Pro license from Settings page with key input field
- **Feature gating** — Free tier limited to 12 of 29 SOC 2 controls with overall score only; Pro unlocks full breakdown, recommendations, PDF reports, evidence upload, and evaluation history
- **Upgrade prompts** — Contextual dialogs when free users click gated features (Upload Evidence, Export PDF) with path to activation
- **LicenseContext** — React context providing tier state, feature checks, and license management to all components
- **UpgradePrompt component** — Reusable upgrade dialog with feature description and "Enter License Key" action
- **License key generator** — Dev-only CLI tool for generating Ed25519 keypairs and signed license keys for testing
- **Tier-aware compliance engine** — Evaluates only allowed controls per tier, redacts per-control details for free users
- **IPC gating** — Main process rejects gated IPC calls (evidence upload, PDF export, evaluation history) for free tier with `upgrade_required` flag
- **Tier indicator in AppBar** — Shows FREE or PRO badge next to app name

### Changed
- Compliance engine constructor now accepts optional `licenseManager` parameter
- Dashboard buttons (Upload Evidence, Export PDF) check license tier before executing
- EvaluationHistory page shows upgrade prompt instead of empty state for free users
- ComplianceScore hides per-control breakdown for free tier with upgrade messaging
- Version bump `1.1.0` → `2.0.0` across all files

---

## [1.1.0]

### Added
- **React ErrorBoundary** — Wraps all page content to prevent white-screen crashes, shows recovery UI
- **Frontend test suite** — 25+ Vitest tests covering ComplianceScore, EvidenceList, Settings, ErrorBoundary, and API service layer using @testing-library/react
- **CI/CD pipeline** — GitHub Actions workflow (`ci.yml`) runs lint, format check, type check, tests, and build on every push/PR
- **Prettier config** — `.prettierrc` with `format` and `format:check` scripts for consistent code style
- **Vitest configuration** — Added test config to `vite.config.ts` with jsdom environment and test setup file

### Changed
- **Complete brand redesign** — Replaced dark/glow/shield/circuit aesthetic with clean, flat SaaS brand identity
  - New logo: Blue (#2563EB) rounded square with white "CG" lettermark (like Notion, Linear, Slack)
  - New banner: White background, clean typography, blue accent lines — no glow, no circuits, no dark backgrounds
  - New favicon: Blue square with white "C" — readable at 16x16
  - Tray icons: Clean blue (normal) and green (active) variants
  - All raster icons regenerated (ICO, PNG at all sizes)
- **App theme overhaul** — Updated Material UI theme to match new brand
  - Primary color: `#0091EA` → `#2563EB` (professional blue)
  - Secondary color: `#00E5FF` → `#10B981` (emerald green)
  - AppBar: Dark navy gradient → clean white with subtle border
  - Footer: Dark `#0A0E1A` → light `#F8FAFC` with border
  - Navigation buttons: Cyan highlights → blue highlights on light blue
  - BETA badge: White-on-dark → blue-on-light-blue
- **Version bump** — `0.1.0-beta` → `1.1.0` across package.json, README, Settings, banner, and footer

### Removed
- Shield + checkmark icon (replaced by CG lettermark)
- Dark gradient backgrounds from AppBar and footer
- Neon cyan accent color (`#00E5FF`)
- Circuit trace patterns, hexagonal nodes, glow filters from all SVGs
- `Shield` icon import from App.tsx

---

## [0.1.0-beta]

### Added
- **Evidence Upload UI** — Dialog form to manually upload policy documents, screenshots, and text evidence mapped to SOC 2 controls
- **File picker** — Native OS file dialog for selecting evidence files (PDF, DOC, images, etc.)
- **Evaluation History** — Timeline view with score trend chart, status indicators, and control breakdowns for all past evaluations
- **Settings page** — App info, database backup, dark mode toggle (placeholder), compliance framework list
- **PDF report export** — Styled HTML-to-PDF compliance reports via Electron's printToPDF (cover page, score breakdown, recommendations)
- **29 SOC 2 controls** — Expanded from 21 to 29 with Confidentiality (C1.1–C1.4) and Processing Integrity (PI1.1–PI1.4) categories
- **App navigation** — Dashboard, Evaluation History, and Settings pages with icon buttons in AppBar
- **Premium README** — Banner, badges, comparison table, architecture diagram, business model, roadmap
- **CHANGELOG.md** — This file
- **LICENSE** — MIT License

### Fixed
- **Electron main process** — Fixed dev server port mismatch (3000 → 5173), production build path (build → dist), added missing IPC handlers
- **SQLite database** — Removed broken `require('remote')`, replaced `setTimeout` race condition with proper async/await, added missing CRUD methods
- **Preload security** — Input validation on all exposed IPC methods, removed unvalidated registry access
- **Compliance engine** — Queries database for frameworks instead of hardcoded return, proper report generation
- **Evidence processor** — Working delete flow, correct SOC 2 control mappings, audit logging
- **Frontend ↔ Electron** — Auto-detects desktop vs web mode, uses IPC in Electron and HTTP in web

### Removed
- Tracked `.pyc`, `__pycache__`, and `.db` files from git
- Placeholder icon README
- Deprecated Electron APIs (`enableRemoteModule`, `worldSafeExecuteJavaScript`)
- Dangerous unvalidated `readRegistryKey` IPC exposure

### Security
- Added root `.gitignore` (Python, Node, IDE, .env, .db files)
- Context isolation enforced in Electron with input validation on every IPC call
- External navigation blocked, `window.open` denied
- SHA-256 file hashing on all stored evidence files
