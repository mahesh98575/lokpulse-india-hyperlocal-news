# Database Design

Schema managed by SQLAlchemy 2.0 ORM (`backend/app/models/`) and Alembic migrations (`backend/alembic/versions/`).

## Core Tables (23 application tables; 24 including `alembic_version`)

1. **`users`** — Accounts, bcrypt password hashes, RBAC role (`reader|editor|admin`), onboarding status.
2. **`user_preferences`** — Explicit home state/district/subdistrict FKs, preferred language (`en|te`), preferred categories, opt-in notification settings.
3. **`user_followed_locations`** — Additional districts/mandals followed without changing home district.
4. **`auth_tokens`** — SHA-256 hashed refresh, email verification, and password reset tokens with expiry and revocation.
5. **`locations`** — Canonical self-referencing hierarchy (`country → state → district → subdistrict → town/village`) with unique `lgd_code`, `slug`, `name`, `name_te`, lat/lon, aliases, boundary license metadata.
6. **`news_sources`** — Registry of RSS/Atom/official government portals with `reuse_permission`, `reliability_tier`, `fetch_interval_minutes`, `etag`, `last_modified`.
7. **`articles`** — Canonical article records with unique normalized `canonical_url`, concise summary, category, `content_kind`, `verification_status`, `editorial_status`, `is_sensitive`, `is_demo`.
8. **`article_locations`** — Many-to-many links distinguishing `primary_event`, `secondary`, and `mentioned` locations with confidence and review flags.
9. **`article_translations`** — Per-language headline/summary/impact records unique on `(article_id, language)`.
10. **`article_images`** — License-gated image references (`permitted|official_public|unverified_do_not_display`).
11. **`article_corrections`** — Immutable audit trail of material edits (`previous_value`, `new_value`, `reason`, `editor_id`).
12. **`news_events`** — Clustered real-world events ("One Story, One Timeline").
13. **`event_sources`** — Publishers linked to a clustered event.
14. **`story_updates`** — Chronological timeline entries distinguishing initial reports, new developments, official updates, and corrections.
15. **`user_followed_stories`** — Readers following developing timelines.
16. **`news_claims`** — Individual factual claims extracted from an article.
17. **`verification_reports`** — Transparent claim-level verification status, independent source count, methodology note, unresolved questions, conflicts.
18. **`verification_evidence`** — Supporting/contradicting/context excerpts tied to reports and claims.
19. **`editorial_reviews`** — Audit log of human editorial decisions and automated holds.
20. **`user_bookmarks`** — Saved articles per user.
21. **`notifications`** — User digest & alert records.
22. **`audio_assets`** — Cached read-aloud audio keyed uniquely by `(article_id, language)`.
23. **`local_issues`** — Moderated civic issues tracker (`pending_moderation → open → acknowledged → in_progress → resolved`).

## PostgreSQL Production Notes

- Add `PostGIS` geometry column (`geometry(MultiPolygon, 4326)`) and `GIST` index when verified open-licensed boundary datasets are loaded.
- Add `pgvector` embedding column (`vector(384)`) with HNSW index when `sentence-transformers` is enabled in production.
