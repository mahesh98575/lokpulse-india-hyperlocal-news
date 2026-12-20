# System Architecture

## High-Level Design

```mermaid
flowchart LR
  User["Reader / Editor Browser"] --> FE["Next.js 15 Frontend (Vercel / Docker)"]
  FE -->|REST API /api/v1| API["FastAPI Backend (Render / Container)"]
  API --> DB["PostgreSQL 16 + PostGIS + pgvector (SQLite dev fallback)"]
  API --> Cache["Redis (Cache & Broker)"]
  Beat["Celery Beat & Worker"] --> Cache
  Beat --> RSS["Registered RSS / Atom / Gov Portals"]
  Beat --> Pipe["11-Agent Processing Pipeline (LangGraph)"]
  Pipe --> AI["Abstract Providers (Ollama/Qwen, BHASHINI, Embeddings, TTS)"]
  Pipe --> DB
  API --> S3["S3-Compatible Object Storage (Audio / Permitted Media)"]
```

## Core Design Principles

1. **India-First Canonical Geography**: Every news article, user home preference, followed location, and civic issue links to a `locations.id` backed by India's LGD identifier—never free-text location strings as primary identity.
2. **Copyright-Safe Ingestion**: Stores original publisher URLs, metadata, and concise excerpts/summaries based on each source's `reuse_permission`. Never republishes full copyrighted articles or unverified photos.
3. **Provider Independence**: AI, translation, embeddings, TTS, storage, and email sit behind clean interfaces in `backend/app/services/providers.py`.
4. **Deterministic Editorial Governance**: Final publication gating (`publish` vs `hold_for_review`) is enforced by backend rules, never delegated solely to an LLM.
5. **Multilingual by Design**: Original articles and translations live in separate tables (`articles` and `article_translations`), supporting English (`en`), Telugu (`te`), and future Indian languages without duplicating canonical articles.
