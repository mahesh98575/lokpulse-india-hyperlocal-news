# Development Status

Last updated: **2026-12-20**

## Completed (Phase 1 MVP + Core Foundations)

- [x] Repository structure, Docker Compose stack (`postgis/postgis:16-3.4`, `redis:7-alpine`, FastAPI, Celery worker, Next.js)
- [x] Normalized SQLAlchemy 2.0 schema (22 tables) + initial Alembic migration applied cleanly (`e1d8b03e0bc7_initial_schema.py`)
- [x] Auth & session management: register, login, logout, bcrypt hashing, JWT access + rotating hashed refresh tokens, email-verification and password-reset token architecture
- [x] Explicit onboarding collecting language (`en`/`te`), home state, home district, optional mandal/town, categories, quiet notification preferences (no IP guessing)
- [x] Canonical LGD geography seeded: India, 12 states/UTs, 9 AP districts including **Chittoor (503)**, **Tirupati (752)**, **Annamayya (753)**, plus 32 mandals/subdistricts (with verified LGD codes for Chittoor mandals)
- [x] Interactive India → State → District map explorer (Leaflet + OpenStreetMap tiles, no invented polygon boundaries) with adaptive search
- [x] News source registry + real RSS/Atom ingestion engine (SSRF protection, `ETag`/`Last-Modified`, `robots.txt` check, URL normalization, dedup, copyright-safe summaries)
- [x] Modular 11-agent LangGraph-compatible pipeline (`backend/app/pipeline/`) with deterministic backend publishing rules
- [x] Transparent TrustLayer verification API + panel (`officially_confirmed`, `corroborated`, `partially_verified`, `unverified`, `disputed`, `false_claim`)
- [x] Separate Telugu (`te`) translation records (`article_translations`) + English/Telugu UI switcher
- [x] Bookmarks, Story Timelines (`One Story, One Timeline`), Daily District Briefing (`Your District in 5 Minutes`), Moderated Local Issues Tracker, Correction History, Ask This News (grounded fallback), Editorial Review Dashboard
- [x] All 16 frontend routes implemented and responsive
- [x] Automated backend test suite (`pytest -v`): **7/7 passing**

## In Progress / Requires External Credentials or Services

- [ ] **Live AI summarization & conversational Ask This News**: Requires Ollama (`LLM_PROVIDER=ollama`, e.g., `qwen2.5:7b-instruct`) or an OpenAI-compatible API key
- [ ] **Automated Telugu translation**: Requires BHASHINI (`BHASHINI_USER_ID`, `BHASHINI_API_KEY`) or local IndicTrans2 service
- [ ] **Vector semantic similarity & clustering**: Requires PostgreSQL `pgvector` extension + `sentence-transformers` (listed in `backend/requirements-prod.txt`)
- [ ] **Server-side cached MP3 audio (TTS)**: Requires configuring `TTS_PROVIDER` credentials (browser Web Speech API fallback works in Phase 1)
- [ ] **SMTP digest delivery**: Currently console dev mode; configure `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD` for production
- [ ] **S3-compatible object storage**: Local storage backend active; add S3/R2 credentials in production

## Not Yet Implemented (Future Phases)

- [ ] All remaining Indian states' districts, subdistricts, and full village directory import from official LGD CSV exports
- [ ] Verified open-licensed GeoJSON boundary polygons (e.g., DataMeet ODbL) mounted under `frontend/public/geo/`
- [ ] Automated live-source verification cross-checker across multiple independent publishers
- [ ] District Development Dashboard backed by live open-government APIs (`data.gov.in`)
- [ ] Playwright end-to-end browser test suite and CI workflow (`.github/workflows`)

## Known Limitations

- Demo seed articles (`is_demo=True`) are clearly marked **Demo Sample** and exist solely for local evaluation.
- Chittoor/Tirupati/Annamayya mandal boundaries reflect the 2024 reference snapshot; Andhra Pradesh administrative reorganizations should be synchronized periodically from `https://lgdirectory.gov.in/`.
- Free hosting tiers cannot reliably host permanent Celery beat workers or local LLMs (Ollama/Qwen). See `docs/deployment.md`.

## Next Recommended Steps

1. Connect GitHub account and push repository.
2. Provision PostgreSQL + PostGIS + pgvector and Redis (Docker locally or managed cloud).
3. Configure live RSS/official feeds and test real ingestion from `/editorial`.
4. Add BHASHINI / Ollama credentials to activate automated Telugu translation and Qwen summarization.
