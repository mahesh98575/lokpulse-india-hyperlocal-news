# Deployment & Infrastructure Guide

## Recommended Topology

- **Frontend**: Vercel (or container host) running Next.js 15 (`frontend/`) with `NEXT_PUBLIC_API_URL` pointing to the backend API.
- **Backend API**: Render / Railway / Cloud Run / Docker host running `uvicorn app.main:app --host 0.0.0.0 --port 8000` (`backend/Dockerfile`).
- **Database**: Managed PostgreSQL 16 with **PostGIS** and **pgvector** extensions (e.g., Supabase, Neon, RDS, or self-hosted).
- **Redis & Background Worker**: Managed Redis (Upstash/Render/Redis Cloud) + dedicated Celery worker & beat service running `celery -A app.workers.celery_app:celery_app worker --loglevel=info`.
- **Object Storage**: Cloudflare R2, AWS S3, or Backblaze B2 for cached audio assets and permitted media.

## Important Hosting Reality Check

Free tiers generally **cannot** reliably run:
1. Always-on Celery Beat ingestion schedulers (they sleep or have hard CPU/memory limits).
2. Local LLM inference (e.g., Ollama running Qwen 2.5 7B/14B requires dedicated RAM or GPU compute).
3. Heavy Sentence Transformers embedding models alongside a web API.

For production, separate: (a) stateless API container, (b) scheduled worker container, (c) managed Postgres+PostGIS, and (d) external or GPU-backed AI inference endpoints.

## Backups

- Enable automated daily PostgreSQL backups (`pg_dump` / managed PITR).
- Store `alembic upgrade head` in your release step before starting new API containers.
- Keep environment secrets solely in your hosting platform's secret manager—never in Git.
