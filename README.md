# LokPulse — AI-Powered Hyperlocal News & Public Intelligence Platform for India

> Configurable brand name (`APP_NAME` / `NEXT_PUBLIC_APP_NAME`). Default: **LokPulse** (`లోక్‌పల్స్`).

A modular, full-stack hyperlocal news and public-interest intelligence platform built for India — starting with **Andhra Pradesh (LGD State 28)**: **Chittoor (LGD 503)**, **Tirupati (LGD 752)**, and **Annamayya (LGD 753)** in **English** and **Telugu**.

## Current Status

Phase 1 (Foundation & Working MVP) plus an engineering audit hardening pass are implemented and verified locally (`10/10` backend `pytest` tests passing, `18/18` Next.js routes building cleanly, `23` application database tables managed via Alembic).

> See [`DEVELOPMENT_STATUS.md`](DEVELOPMENT_STATUS.md) for the complete breakdown of implemented features, demo-only records, unconfigured AI/cloud providers, known risks, and next steps.

## Implemented Features

- **Canonical India-First Geography**: LGD-aligned hierarchy (`country → state → district → subdistrict/mandal → town/village`) with adaptive search, strict parent-hierarchy validation, and an interactive **Leaflet + OpenStreetMap** drill-down map (no fabricated district polygon boundaries). Seeded with 12 Indian states/UTs, 9 AP districts (including Chittoor `503`, Tirupati `752`, Annamayya `753`), and 32 mandals/subdistricts.
- **Authentication & Explicit Onboarding**: Registration, login, logout (scoped refresh-token revocation), `bcrypt` password hashing, JWT access + rotating hashed refresh tokens, email-verification and password-reset token DB architecture, explicit language/state/district/mandal/category onboarding (no IP geolocation guessing), and followed districts.
- **Copyright-Safe RSS/Atom Ingestion**: Source registry with reuse-permission tracking, HTTP `ETag` / `Last-Modified` caching, `robots.txt` check (blocks `401`/`403`), SSRF blocking (`validate_safe_external_url`), UTC timestamp parsing (`calendar.timegm`), `canonical_url` + `content_hash` deduplication, inactive-source guard, and gating discovered feed image URLs as `unverified_do_not_display`.
- **11-Agent Processing Pipeline (Deterministic Core)**: LangGraph-compatible state graph (`backend/app/pipeline/`) with deterministic sanitization, LGD location matching, multi-label classification, numeric entity extraction, sensitivity gating, and final editorial holding (`hold_for_review`).
- **Transparent TrustLayer Verification**: Claim-level verification panel displaying status badges (`officially_confirmed`, `corroborated`, `partially_verified`, `unverified`, `disputed`, `false_claim`), extracted claims, supporting/contrasting evidence links, independent source counts, conflicting information, verification timestamps, and unresolved questions — never an opaque AI truth score.
- **Reader & Civic Features**:
  - Personalized / District / Category / Followed feeds (`selectinload` exact pagination)
  - Separate Telugu (`te`) & English (`en`) translation records (`article_translations`) + bilingual UI switcher
  - One Story, One Timeline (`/stories` with `?story=<id>` deep links)
  - How Does This Affect My Area? (confirmed vs potential vs unknown impact)
  - Ask This News (strictly grounded extractive fallback; optional LLM when configured)
  - Your District in 5 Minutes (`/briefing` with dynamic district selector & browser speech synthesis fallback)
  - Moderated Local Issues Tracker (`/issues` + `GET /api/v1/issues/mine` + editor `GET /api/v1/issues/pending` queue)
  - Bookmarks, immutable correction history, notifications API (`GET /api/v1/notifications`, mark-read)
  - Editorial Dashboard (`/editorial`) with review queue, civic issues moderation, audit log, RSS trigger, and live provider status cards
- **Security Hardening**: `SlowAPIMiddleware` (`180/min`), security response headers (`nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`), production runtime guard refusing default `SECRET_KEY` / `SEED_DEMO_DATA=true` / default admin password, and `/storage` static mount for local audio assets.

## Tech Stack

- **Frontend**: Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS v4, Leaflet, Lucide Icons
- **Backend**: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, SlowAPI, Feedparser, HTTPX, PyJWT, Bcrypt
- **Database & Workers**: PostgreSQL 16 + PostGIS (`docker-compose.yml`, ready for `pgvector` extension) with SQLite fallback for local dev/tests; Redis + Celery Beat worker schedule
- **Configurable AI & Cloud Providers** (optional, abstracted in `backend/app/services/providers.py`): Ollama (Qwen-family), BHASHINI / IndicTrans2, Sentence Transformers, TTS provider, SMTP email, S3-compatible storage

## Repository Structure

```text
hyperlocal-news/
├── backend/                  # FastAPI API, ORM models (23 app tables), Alembic, ingestion, pipeline, Celery, tests
├── frontend/                 # Next.js 15 App Router UI (18 routes), Leaflet map, English/Telugu i18n
├── docs/                     # Architecture, database design, AI pipeline, deployment, data sources & licensing
├── docker-compose.yml        # PostgreSQL/PostGIS, Redis, Backend, Celery worker, Frontend
├── .env.example              # Environment configuration template (no secrets)
├── LICENSE                   # Proprietary Software License — All Rights Reserved
├── CONTRIBUTING.md           # Contribution guidelines
├── SECURITY.md               # Security policy & hardening checklist
├── THIRD_PARTY_NOTICES.md    # Open-source, map, LGD, and publisher attribution notices
└── DEVELOPMENT_STATUS.md     # Audited status tracker across Phases 1–6
```

## Local Setup

### 1. Backend (FastAPI + SQLite dev fallback)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

- OpenAPI docs: `http://localhost:8000/docs`
- Health & provider status: `http://localhost:8000/api/v1/health`
- Dev editorial account (change before any public deployment): `editor@lokpulse.example` / `ChangeMeInDev!2026`

### 2. Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

For a local production build, `next.config.ts` uses `output: "standalone"` (used by `frontend/Dockerfile`). After `npm run build`, run `node .next/standalone/server.js` (with `public/` and `.next/static/` copied inside `.next/standalone/`).

### 3. Docker Compose (PostgreSQL + PostGIS + Redis + Celery)

> Note: `postgis/postgis:16-3.4` includes PostGIS but does not bundle `pgvector`. See `docs/deployment.md` and `DEVELOPMENT_STATUS.md` before enabling vector embeddings.

```bash
cp .env.example .env
docker compose up --build
```

## Running Tests & Validation

```bash
# Backend tests (currently 10/10 passing on SQLite)
cd backend
.venv/bin/pytest -v

# Frontend typecheck & production build (18/18 routes)
cd frontend
npm run typecheck && npm run build
```

## Cloud Deployment (Render + Vercel)

See [`docs/deployment.md`](docs/deployment.md) for full step-by-step instructions to deploy:
- **Backend + PostgreSQL**: [Render](https://render.com/) (Docker web service using `backend/Dockerfile`, root directory `backend`, plus managed PostgreSQL + optional Redis/worker)
- **Frontend**: [Vercel](https://vercel.com/) (Next.js project with root directory `frontend` and `NEXT_PUBLIC_API_URL` pointing to your Render backend's `/api/v1`)

## Important Notice on Demo Data

Articles tagged **`Demo Sample`** (`is_demo=True`) are synthetic local evaluation records created so every UI and verification workflow can be tested immediately. They are **not** live news reports. Set `SEED_DEMO_DATA=false` in production and connect approved RSS/API feeds from `/editorial`.

## License & Attribution

**Proprietary Software License — All Rights Reserved**

Copyright (c) 2026 **Tabdula Mahesh**. All rights reserved.

This license covers **only** the original source code, architecture, original documentation, and original materials authored for this project. Access to this repository (including public access on GitHub) does **not** grant permission to copy, reproduce, modify, distribute, sublicense, sell, or create derivative works without prior written permission.

Third-party libraries, datasets, AI models, map tiles (© OpenStreetMap contributors), LGD identifiers (`lgdirectory.gov.in`), images, and external news content remain the property of their respective owners and are governed by their own licenses and terms. See [`LICENSE`](LICENSE), [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md), and [`docs/data-sources-and-licensing.md`](docs/data-sources-and-licensing.md).

For licensing or permission inquiries, contact: **maheshtabjula@gmail.com**.
