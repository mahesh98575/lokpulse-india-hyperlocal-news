# Development Status (Audited Engineering Review)

Last audited: **2026-12-20**

## Verification Snapshot

- **Backend automated tests** (`pytest -v`): **10/10 passed** (1 deprecation warning from `starlette.testclient`)
- **Database schema**: **23 application tables** (24 including `alembic_version`), managed via Alembic (`e1d8b03e0bc7` → `a6747d0e2287`)
- **Frontend build**: `tsc --noEmit` and `next build` verified cleanly across all 18 routes
- **Local runtime verified**: FastAPI (`:8000`, SQLite dev DB) + Next.js (`:3000`); Docker Compose / PostgreSQL+PostGIS / Redis / Celery have **not** yet been executed end-to-end in this environment

## 1. Genuinely Implemented & Tested

- **Auth & Sessions**: Register, login, logout (scoped refresh-token revocation), `bcrypt` password hashing, JWT access + rotating hashed refresh tokens, email-verification and password-reset token DB architecture.
- **Explicit Onboarding & Preferences**: Language (`en`/`te`), home state/district/mandal with strict LGD parent hierarchy validation (`PATCH /api/v1/users/preferences`), categories, quiet opt-in notification settings, followed districts.
- **Canonical LGD Geography**: India, 12 states/UTs, 9 AP districts including **Chittoor (`503`)**, **Tirupati (`752`)**, **Annamayya (`753`)**, 32 mandals/subdistricts, adaptive `/locations/search`, interactive **Leaflet + OpenStreetMap** map (no fabricated polygons).
- **Copyright-Safe RSS/Atom Ingestion**: Source registry, SSRF blocking, `ETag`/`Last-Modified` headers, `robots.txt` check (explicitly disallows 401/403), UTC date parsing (`calendar.timegm`), `canonical_url` + `content_hash` deduplication, inactive-source guard, and gating discovered feed image URLs as `unverified_do_not_display`.
- **11-Agent Processing Pipeline (Deterministic Core)**: HTML/script/prompt-injection sanitization, LGD location matching, multi-label classification, numeric entity extraction, sensitivity flagging, and deterministic editorial holding (`hold_for_review`).
- **Editorial Governance & Moderation**: `/editorial` dashboard now wires review queue, approve/reject decisions, **pending civic issues moderation** (`GET /api/v1/issues/pending`), **editorial audit log**, source RSS ingestion trigger, and honest provider status cards.
- **Reader Features**: Personalized/district/category/followed feeds (using `selectinload` for exact pagination), bilingual English/Telugu records (`article_translations`), bookmarks, story timelines with deep links (`/stories?story=<id>`), daily district briefing with dynamic district selector, moderated civic issues (`/issues` + `GET /api/v1/issues/mine`), `GET /api/v1/notifications` + mark-read, TrustLayer panel showing claims, evidence links, conflicting info & verification timestamp, and grounded extractive `Ask This News`.
- **Security Hardening**: `SlowAPIMiddleware` active (`180/minute`), security response headers (`nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`), production runtime guard refusing insecure default `SECRET_KEY` / `SEED_DEMO_DATA=true` / default admin password, and `/storage` static mount when `STORAGE_PROVIDER=local`.

## 2. Partially Implemented / Local Demo Only

- **Demo Seed Content**: All 8 seeded articles (`is_demo=True`), 1 story timeline, and 2 civic issues are clearly marked **`Demo Sample`** — not live publisher news.
- **Audio Read-Aloud**: Server endpoint caches per `(article, language)` and mounts `/storage`, but returns `status: "unavailable"` until `TTS_PROVIDER` credentials are configured; UI falls back to browser Web Speech API (cancels on unmount).
- **Notifications**: Database table and `GET`/`POST /read` API exist, but no scheduled email sender or notification bell UI exists yet.
- **Settings Page**: `/settings` currently fetches Andhra Pradesh districts only; cascading State → District → Mandal parity with `/onboarding` is pending.

## 3. Missing Integrations / Not Yet Implemented

- **External AI / Cloud Providers (unconfigured, no fake mocks)**:
  - `LLM_PROVIDER` (`ollama` / Qwen 2.5 or OpenAI-compatible API) for real summarization and conversational `Ask This News`
  - `TRANSLATION_PROVIDER` (`bhashini` / IndicTrans2) for automated Telugu translation
  - `EMBEDDING_PROVIDER` (`sentence-transformers` + `pgvector`) for semantic deduplication, clustering, and recommendations
  - `TTS_PROVIDER` for server-side cached MP3 audio
  - `SMTP` email delivery for verification, password reset, and daily digests
  - `S3`-compatible object storage
- **Unbuilt Product Pages / Features**:
  - District Development Dashboard (source-backed public project/indicator data)
  - `/forgot-password` and `/verify-email` frontend forms (backend token endpoints exist)
  - UI forms in `/editorial` for creating new sources (`POST /api/v1/sources`) and logging article corrections (`POST /api/v1/editorial/articles/{id}/corrections`)
  - Automated live cross-source verification engine (beyond single-source ingestion triage)
  - Remaining Indian states' districts, subdistricts, and full village directory from official LGD CSV exports
  - Verified open-licensed GeoJSON boundary polygons under `frontend/public/geo/`
  - Playwright E2E tests and GitHub Actions CI workflow

## 4. Known Technical Risks & Limitations

- **JWT Storage (`localStorage`)**: Currently stored in `window.localStorage` (accessible to XSS). Phase 6 hardening should migrate to `HttpOnly; Secure; SameSite=Lax` cookies with CSRF protection.
- **`docker-compose.yml` Postgres & `pgvector`**: Uses `postgis/postgis:16-3.4`, which provides PostGIS but does **not** bundle `pgvector`; a custom Dockerfile or `pgvector`+`postgis` image is needed when enabling semantic vectors.
- **`next start` vs `output: "standalone"`**: `next.config.ts` sets `output: "standalone"` (fixed Dockerfile path to `./.next/static`). For direct production Node runs, execute `node .next/standalone/server.js` after copying `public/` and `.next/static/`.
- **Live RSS Fetching Not Yet Smoke-Tested Against External Hosts**: Feed ingestion is thoroughly tested with controlled XML fixtures; live publisher endpoints (`pib.gov.in`, `thehindu.com`) should be manually tested from a networked deployment after confirming current feed terms.
- **No PostgreSQL CI Test Run Yet**: All automated tests currently execute on SQLite (schema compatibility fixed for `Boolean` on `verification_evidence.is_official`, but real Postgres test execution is still required before launch).
- **Email/Password Reset Rate Limits**: Global `180/min` SlowAPI middleware is active; stricter per-route limits (e.g., `10/min` on `/auth/login` and `/auth/register`) should be added before public traffic.

## 5. Exact Next Steps

1. Connect GitHub, push `main`, and add GitHub Actions CI running `pytest` (against PostgreSQL 16 + SQLite) and `npm run typecheck && npm run build`.
2. Switch `docker-compose.yml` DB image to include both PostGIS and `pgvector`, and run `docker compose up --build` smoke verification.
3. Add stricter per-endpoint rate limits on `/auth/*` and migrate session tokens to `HttpOnly` cookies with CSRF protection.
4. Build `/forgot-password`, `/verify-email`, source-creation/correction forms in `/editorial`, and cascading State→District→Mandal selectors in `/settings`.
5. Configure live AI/translation credentials (`Ollama`/Qwen, `BHASHINI`, `SMTP`, `S3`) and verify real RSS ingestion against approved publisher feeds.
