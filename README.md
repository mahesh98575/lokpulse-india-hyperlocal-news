# LokPulse — AI-Powered Hyperlocal News & Public Intelligence Platform for India

> Configurable brand name (`APP_NAME` / `NEXT_PUBLIC_APP_NAME`). Default: **LokPulse** (`లోక్‌పల్స్`).

A modular, full-stack hyperlocal news and public-interest intelligence platform built for India—starting with **Andhra Pradesh (LGD State 28)**: **Chittoor (LGD 503)**, **Tirupati (LGD 752)**, and **Annamayya (LGD 753)** in **English** and **Telugu**.

## Key Capabilities (Implemented in Phase 1 + Foundation)

- **Canonical India-First Geography**: LGD-aligned hierarchy (`country → state → district → subdistrict/mandal → town/village`) with adaptive search and interactive **Leaflet + OpenStreetMap** drill-down map (no fabricated district polygon boundaries).
- **Authentication & Explicit Onboarding**: Registration, login, logout, bcrypt password hashing, JWT access tokens + rotating hashed refresh tokens, email-verification and password-reset token architecture, explicit language/state/district/mandal/category onboarding (no IP geolocation guessing), and followed districts.
- **Copyright-Safe RSS/Atom Ingestion**: Source registry with reuse-permission tracking, HTTP `ETag` / `Last-Modified` conditional caching, `robots.txt` check, SSRF policy blocking private/loopback/link-local hosts, URL canonicalization, deduplication, and concise summary/link-only storage.
- **Modular 11-Agent Processing Pipeline**: LangGraph-compatible state graph (`backend/app/pipeline/`) with deterministic backend rules for sanitization, LGD location matching, category classification, sensitivity gating, and final editorial publishing decisions (`publish` vs `hold_for_review`).
- **Transparent TrustLayer Verification**: Claim-level verification reports (`officially_confirmed`, `corroborated`, `partially_verified`, `unverified`, `disputed`, `false_claim`), supporting evidence links, independent source counts, and unresolved questions—never an opaque AI truth score.
- **Unique Product Flows**:
  - One Story, One Timeline (`/stories`)
  - How Does This Affect My Area? (confirmed vs potential vs unknown impact)
  - Ask This News (strictly grounded extractive/LLM Q&A)
  - Your District in 5 Minutes (`/briefing`)
  - Moderated Local Issues Tracker (`/issues`)
  - Immutable Correction History & Editorial Review Dashboard (`/editorial`)
  - On-demand Audio Read-Aloud endpoint (`TTS_PROVIDER` cached assets + browser Web Speech fallback)
- **Multilingual Foundation**: Separate `article_translations` records for Telugu (`te`) and English (`en`) plus full bilingual UI switcher.

## Tech Stack

- **Frontend**: Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS v4, Leaflet, Lucide Icons
- **Backend**: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, SlowAPI, Feedparser, HTTPX, PyJWT, Bcrypt
- **Database & Workers**: PostgreSQL 16 + PostGIS (`docker-compose.yml`, ready for pgvector) with zero-setup SQLite fallback for local dev/testing; Redis + Celery Beat worker schedule
- **AI Provider Abstractions**: Ollama (Qwen-family compatible), BHASHINI/IndicTrans2, Sentence Transformers, configurable TTS & S3-compatible storage

## Repository Structure

```
hyperlocal-news/
├── backend/                  # FastAPI API, ORM models, Alembic, ingestion, 11-agent pipeline, Celery, tests
├── frontend/                 # Next.js 15 App Router UI (16 routes), Leaflet map, i18n
├── docs/                     # Architecture, DB design, AI pipeline, deployment, data sources & licensing
├── docker-compose.yml        # PostgreSQL/PostGIS, Redis, Backend, Celery worker, Frontend
├── .env.example              # Environment configuration template (no secrets)
├── LICENSE                   # Proprietary All Rights Reserved template for original code
├── THIRD_PARTY_NOTICES.md    # Third-party libraries, map data, and publisher attribution
└── DEVELOPMENT_STATUS.md     # Honest progress tracker across Phases 1–6
```

## Quick Start (Local Development)

### 1. Backend (FastAPI + SQLite dev fallback)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

- API docs (OpenAPI): `http://localhost:8000/docs`
- Health & provider status: `http://localhost:8000/api/v1/health`
- Dev editorial account (change before any public deployment): `editor@lokpulse.example` / `ChangeMeInDev!2026`

### 2. Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

For a local production build, `next.config.ts` uses `output: "standalone"` (used by `frontend/Dockerfile`). After `npm run build`, run `node .next/standalone/server.js` (with `public/` and `.next/static/` present inside `.next/standalone/`).

### 3. Full Stack with PostgreSQL + PostGIS + Redis + Celery (Docker Compose)

> Note: `postgis/postgis:16-3.4` includes PostGIS but does not bundle `pgvector`. See `DEVELOPMENT_STATUS.md` and `docs/deployment.md` before enabling vector embeddings.

```bash
cp .env.example .env
docker compose up --build
```

## Running Tests

```bash
cd backend
.venv/bin/pytest -v   # Currently 10/10 passing on SQLite
```

```bash
cd frontend
npm run typecheck && npm run build
```

## Copyright, Licensing & Third-Party Attribution

- **Original Code**: Proprietary — All Rights Reserved (see [`LICENSE`](LICENSE)).
- **Third-Party Components & Map/Publisher Rights**: See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) and [`docs/data-sources-and-licensing.md`](docs/data-sources-and-licensing.md).
- Articles flagged **`Demo Sample`** (`is_demo=True`) are synthetic local evaluation records and are NOT live news reports.
