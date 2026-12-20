# Deployment & Infrastructure Guide (Render + Vercel)

## Recommended Production Topology

- **Frontend**: [Vercel](https://vercel.com/) — Next.js 15 App Router (`frontend/`)
- **Backend API**: [Render](https://render.com/) — Docker Web Service (`backend/Dockerfile`)
- **Database**: Managed PostgreSQL 16 (Render PostgreSQL, Neon, Supabase, or RDS) with **PostGIS** (and **pgvector** when enabling semantic embeddings)
- **Redis & Background Worker (Optional Phase 2+)**: Managed Redis + Render Background Worker running `celery -A app.workers.celery_app:celery_app worker --loglevel=info`
- **Object Storage (Optional)**: Cloudflare R2, AWS S3, or Backblaze B2 for cached audio assets and permitted media

---

## Step 1: Deploy PostgreSQL + Backend API on Render

1. Sign in to [Render](https://render.com/) and connect your GitHub account.
2. **Create PostgreSQL Database**:
   - Click **New + → PostgreSQL**.
   - Name: `lokpulse-db`, Region: **Singapore** (closest Render region to India).
   - Copy the **Internal Database URL** (convert prefix `postgres://` or `postgresql://` to `postgresql+psycopg://`).
3. **Create Backend Web Service**:
   - Click **New + → Web Service** and select your GitHub repository.
   - **Root Directory**: `backend`
   - **Runtime**: `Docker` (uses `backend/Dockerfile`)
   - **Start Command / Pre-Deploy**: Run migrations before serving traffic:
     - Pre-Deploy Command: `alembic upgrade head`
     - Container Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
     *(Note: Ensure `backend/Dockerfile` reads `${PORT:-8000}` or override Start Command in Render to `--port $PORT`.)*
   - **Environment Variables** (never commit secrets to Git):
     ```env
     ENVIRONMENT=production
     DEBUG=false
     APP_NAME=LokPulse
     APP_NAME_TE=లోక్‌పల్స్
     SECRET_KEY=<generate-a-random-64-char-hex-string>
     DATABASE_URL=postgresql+psycopg://<user>:<password>@<host>/<db>
     CORS_ORIGINS=https://<your-vercel-app>.vercel.app
     SEED_DEMO_DATA=false
     BOOTSTRAP_ADMIN_EMAIL=maheshtabjula@gmail.com
     BOOTSTRAP_ADMIN_PASSWORD=<strong-unique-password>
     ```
     > Important: `Settings.validate_runtime_security()` intentionally blocks startup in `ENVIRONMENT=production` if `SECRET_KEY` is still the dev placeholder, `SEED_DEMO_DATA=true`, or `BOOTSTRAP_ADMIN_PASSWORD` is left as the default!
4. **Seed Canonical LGD Locations** (run once via Render Shell after first deploy if `SEED_DEMO_DATA=false`):
   ```bash
   python -c "from app.core.database import SessionLocal; from app.services.seed import seed_locations, seed_sources, seed_bootstrap_admin; db=SessionLocal(); locs=seed_locations(db); seed_sources(db, locs); seed_bootstrap_admin(db, locs); db.close()"
   ```
5. Verify live backend health:
   - `https://<your-render-service>.onrender.com/api/v1/health`
   - OpenAPI docs: `https://<your-render-service>.onrender.com/docs`

---

## Step 2: Deploy Frontend on Vercel

1. Sign in to [Vercel](https://vercel.com/) and click **Add New → Project**.
2. Import your GitHub repository.
3. Configure Build Settings:
   - **Framework Preset**: `Next.js`
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build` (default)
4. Add **Environment Variables**:
   ```env
   NEXT_PUBLIC_APP_NAME=LokPulse
   NEXT_PUBLIC_APP_NAME_TE=లోక్‌పల్స్
   NEXT_PUBLIC_API_URL=https://<your-render-service>.onrender.com/api/v1
   NEXT_PUBLIC_DEFAULT_LANGUAGE=en
   ```
5. Click **Deploy**.
6. Copy your live Vercel URL (e.g. `https://lokpulse.vercel.app`) and update `CORS_ORIGINS` on Render to match **exactly** (no trailing slash), then redeploy Render backend.

---

## Step 3: Optional Background Worker & AI Providers

- **Celery Worker / Redis**: Free web tiers sleep and cannot reliably run permanent Celery Beat schedulers. Add a Render **Key Value (Redis)** instance + paid **Background Worker** when ready for scheduled 10–60 min RSS polling.
- **AI / Translation / TTS / SMTP / S3**: Configure `LLM_PROVIDER=ollama` (on GPU/RAM-backed host), `TRANSLATION_PROVIDER=bhashini` (`BHASHINI_USER_ID`, `BHASHINI_API_KEY`), `TTS_PROVIDER`, `SMTP_*`, and `S3_*` via Render's environment manager.

## Hosting Reality Check

Free tiers generally **cannot** reliably run:
1. Always-on Celery Beat ingestion schedulers.
2. Local LLM inference (e.g., Ollama running Qwen 2.5 7B/14B).
3. Heavy Sentence Transformers embedding models alongside a web API.

## Backups & Maintenance

- Enable automated daily PostgreSQL backups (`pg_dump` / managed PITR).
- Run `alembic upgrade head` in your release step before starting new API containers.
- Note: `docker-compose.yml` uses `postgis/postgis:16-3.4` (PostGIS only, no `pgvector`); use a combined PostGIS + `pgvector` image when enabling vector embeddings.
