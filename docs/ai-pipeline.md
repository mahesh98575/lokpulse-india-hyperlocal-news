# AI Processing Pipeline (11 Modular Agents)

Orchestrated via `backend/app/pipeline/graph.py` (uses `langgraph.graph.StateGraph` when `langgraph` is installed, with identical deterministic sequential fallback in minimal Phase 1 setups).

| # | Agent | Mode | Responsibility |
|---|-------|------|----------------|
| 1 | Source Discovery | Deterministic | Tracks feed URLs, ETag/Last-Modified, normalizes discovery state |
| 2 | Content Extraction | Deterministic | Strips scripts/HTML/control chars; defends against prompt injection |
| 3 | Location Intelligence | Deterministic (+ optional LLM) | Matches canonical LGD locations, separates `primary_event` vs `mentioned` |
| 4 | News Classification | Deterministic (+ optional LLM) | Multi-label category assignment & `content_kind` detection |
| 5 | Deduplication & Clustering | Deterministic (+ pgvector prod) | Canonical URL dedup, content hash, numeric entity extraction |
| 6 | Verification Triage | Deterministic | Flags sensitive topics (`crime`, `politics`, `health`, allegations); sets transparent initial status |
| 7 | Summarization | Optional LLM (Ollama/Qwen) | Produces concise 50–90 word summaries without inventing facts |
| 8 | Translation | On-demand (`BHASHINI`/IndicTrans2) | Stores separate `article_translations` records preserving facts/numbers |
| 9 | Audio | On-demand (`TTS_PROVIDER`) | Generates & caches per-`(article, language)` audio in `audio_assets` |
| 10 | Recommendation | Query-time deterministic + future vector | Ranks by home/followed districts + categories with *"Why am I seeing this?"* explanations |
| 11 | Editorial & Publishing Gate | Strictly Deterministic | Holds sensitive or unlocated items in `hold_for_review` for human editors |
