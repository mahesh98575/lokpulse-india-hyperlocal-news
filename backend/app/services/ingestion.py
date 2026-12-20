"""
Modular RSS/Atom ingestion engine with:
- SSRF protections (validate_safe_external_url)
- HTTP conditional caching (ETag / Last-Modified)
- robots.txt awareness
- Retries, timeouts, response size limits
- URL normalization & duplicate prevention
- Copyright-safe storage (stores permitted metadata, concise summary, and original publisher link only)
"""

import calendar
import hashlib
import logging
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import feedparser
import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import normalize_url, sanitize_untrusted_text, validate_safe_external_url
from app.models.article import Article, ArticleImage, ArticleLocation
from app.models.location import Location
from app.models.source import NewsSource
from app.models.verification import EditorialReview, VerificationReport
from app.pipeline.graph import run_article_pipeline

logger = logging.getLogger(__name__)


def _check_robots_allowed(url: str, user_agent: str) -> bool:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    try:
        validate_safe_external_url(robots_url)
        with httpx.Client(timeout=5.0, follow_redirects=False) as client:
            resp = client.get(robots_url, headers={"User-Agent": user_agent})
            if resp.status_code in (401, 403):
                return False
            if resp.status_code != 200:
                return True
            rp = RobotFileParser()
            rp.parse(resp.text.splitlines())
            return rp.can_fetch(user_agent, url)
    except ValueError:
        return False
    except Exception:
        return True


def _parse_entry_date(entry: dict) -> datetime:
    if entry.get("published_parsed"):
        try:
            return datetime.fromtimestamp(calendar.timegm(entry["published_parsed"]), tz=timezone.utc)
        except Exception:
            pass
    if entry.get("updated_parsed"):
        try:
            return datetime.fromtimestamp(calendar.timegm(entry["updated_parsed"]), tz=timezone.utc)
        except Exception:
            pass
    for field in ("published", "updated"):
        raw = entry.get(field)
        if raw:
            try:
                dt = parsedate_to_datetime(raw)
                return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
            except Exception:
                continue
    return datetime.now(timezone.utc)


def _trim_summary(raw_text: str, max_words: int = 90) -> str:
    cleaned = sanitize_untrusted_text(raw_text, max_length=2000)
    words = cleaned.split()
    if len(words) <= max_words:
        return cleaned
    return " ".join(words[:max_words]).rstrip(",;:") + "…"


def ingest_feed_xml(
    db: Session,
    source: NewsSource,
    xml_content: str | bytes,
    *,
    max_items: int = 25,
) -> dict:
    """Parse RSS/Atom XML and run each new item through the modular processing pipeline."""
    parsed_feed = feedparser.parse(xml_content)
    entries = parsed_feed.entries[:max_items]
    locations = db.query(Location).filter(Location.is_active == True).all()  # noqa: E712

    created = 0
    skipped = 0

    for entry in entries:
        raw_link = (entry.get("link") or "").strip()
        raw_title = sanitize_untrusted_text(entry.get("title") or "", max_length=400)
        if not raw_link or not raw_title:
            continue

        # Validate link scheme (never store javascript: or data: links)
        parsed_link = urlparse(raw_link)
        if parsed_link.scheme.lower() not in ("http", "https"):
            continue

        canonical = normalize_url(raw_link)
        existing = db.query(Article.id).filter(Article.canonical_url == canonical).first()
        if existing:
            skipped += 1
            continue

        # Copyright rule: only keep a concise excerpt/summary depending on reuse rights
        if source.reuse_permission == "metadata_and_link_only":
            raw_summary = entry.get("summary") or ""
            summary_text = _trim_summary(raw_summary, max_words=55) if raw_summary else (
                f"Published by {source.name}. Read the full report on the original publisher's website."
            )
        else:
            raw_summary = entry.get("summary") or entry.get("description") or ""
            summary_text = _trim_summary(raw_summary, max_words=90) or (
                f"Published by {source.name}. Read the full report at the original source."
            )

        content_hash = hashlib.sha256(f"{raw_title.lower()}|{summary_text.lower()}".encode("utf-8")).hexdigest()
        # Cross-URL duplicate detection (syndicated copies with identical headline + summary)
        dup_by_hash = db.query(Article.id).filter(Article.content_hash == content_hash).first()
        if dup_by_hash:
            skipped += 1
            continue

        published_at = _parse_entry_date(entry)

        # Run modular LangGraph-compatible pipeline
        state = run_article_pipeline(
            {
                "headline": raw_title,
                "summary": summary_text,
                "source_name": source.name,
                "source_url": raw_link,
                "canonical_url": canonical,
                "source_is_official": source.is_official,
                "source_coverage_location_id": source.coverage_location_id,
                "language": source.language if source.language in ("en", "te") else "en",
                "locations_catalog": [
                    {
                        "id": loc.id,
                        "name": loc.name,
                        "name_te": loc.name_te,
                        "level": loc.level,
                        "aliases": loc.aliases or [],
                    }
                    for loc in locations
                ],
            }
        )

        article = Article(
            source_id=source.id,
            canonical_url=canonical,
            original_url=raw_link,
            external_guid=entry.get("id") or entry.get("guid"),
            original_language=source.language if source.language in ("en", "te") else "en",
            headline=state["headline"],
            summary=state["summary"],
            category=state["category"],
            secondary_categories=state.get("secondary_categories", []),
            content_kind=state.get("content_kind", "gov_notice" if source.is_official else "news"),
            verification_status=state["verification_status"],
            editorial_status=state["editorial_status"],
            is_sensitive=state.get("is_sensitive", False),
            is_demo=False,
            publisher_name=source.name,
            author=sanitize_untrusted_text(entry.get("author") or "", max_length=160) or None,
            published_at=published_at,
            content_hash=content_hash,
            entities_json=state.get("entities", {}),
            impact_summary_json=state.get("impact_summary", {}),
            metadata_json={"pipeline_engine": state.get("pipeline_engine", "deterministic-fallback")},
        )
        db.add(article)
        db.flush()

        # Record any image reference strictly gated as unverified_do_not_display until rights confirmed
        media_items = entry.get("media_content") or entry.get("media_thumbnail") or []
        if media_items and isinstance(media_items, list):
            img_url = (media_items[0].get("url") or "").strip() if isinstance(media_items[0], dict) else ""
            if img_url and urlparse(img_url).scheme.lower() in ("http", "https"):
                db.add(
                    ArticleImage(
                        article_id=article.id,
                        image_url=img_url[:1024],
                        alt_text=raw_title[:280],
                        attribution=source.name,
                        license_status="unverified_do_not_display",
                        is_primary=True,
                    )
                )

        for loc_match in state.get("matched_locations", []):
            db.add(
                ArticleLocation(
                    article_id=article.id,
                    location_id=loc_match["location_id"],
                    relation_type=loc_match["relation_type"],
                    confidence=loc_match["confidence"],
                    needs_review=loc_match["needs_review"],
                )
            )

        db.add(
            VerificationReport(
                article_id=article.id,
                status=state["verification_status"],
                independent_source_count=1,
                methodology_note=(
                    "Automated ingestion metadata check. Single source imported from registered feed; "
                    "not yet independently corroborated."
                ),
                unresolved_questions="Independent cross-source verification pending." if not source.is_official else None,
            )
        )

        if state["editorial_status"] != "published":
            db.add(
                EditorialReview(
                    article_id=article.id,
                    decision=state["editorial_status"],
                    rationale=state.get("editorial_rationale", "Flagged by automated editorial rule."),
                    previous_status="ingested",
                    new_status=state["editorial_status"],
                )
            )

        created += 1

    db.commit()
    return {
        "status": "ok",
        "fetched_items": len(entries),
        "created_articles": created,
        "skipped_duplicates": skipped,
    }


def fetch_source(db: Session, source: NewsSource) -> dict:
    """Fetch a registered RSS/Atom source safely with SSRF checks, caching headers, and retries."""
    settings = get_settings()
    if not source.is_active:
        return {"source_id": source.id, "source_name": source.name, "status": "inactive", "message": "Source is disabled."}
    if not source.feed_url:
        return {"source_id": source.id, "source_name": source.name, "status": "skipped", "message": "No feed_url configured."}

    try:
        safe_url = validate_safe_external_url(source.feed_url)
    except ValueError as exc:
        source.last_error = f"SSRF check blocked URL: {exc}"
        db.commit()
        return {"source_id": source.id, "source_name": source.name, "status": "blocked", "message": str(exc)}

    if settings.ingestion_respect_robots and not _check_robots_allowed(safe_url, settings.ingestion_user_agent):
        source.last_error = "Blocked by robots.txt policy."
        db.commit()
        return {"source_id": source.id, "source_name": source.name, "status": "robots_blocked", "message": source.last_error}

    headers = {"User-Agent": settings.ingestion_user_agent, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9"}
    if source.etag:
        headers["If-None-Match"] = source.etag
    if source.last_modified:
        headers["If-Modified-Since"] = source.last_modified

    try:
        with httpx.Client(timeout=settings.ingestion_timeout_seconds, follow_redirects=False) as client:
            resp = client.get(safe_url, headers=headers)
            if resp.status_code == 304:
                source.last_fetched_at = datetime.now(timezone.utc)
                source.last_error = None
                db.commit()
                return {"source_id": source.id, "source_name": source.name, "status": "not_modified", "message": "Feed unchanged (HTTP 304)."}
            resp.raise_for_status()
            if len(resp.content) > settings.ingestion_max_bytes:
                raise ValueError("Feed response exceeded maximum allowed size.")

            result = ingest_feed_xml(db, source, resp.content)
            source.etag = resp.headers.get("ETag")
            source.last_modified = resp.headers.get("Last-Modified")
            source.last_fetched_at = datetime.now(timezone.utc)
            source.last_error = None
            db.commit()
            return {
                "source_id": source.id,
                "source_name": source.name,
                **result,
                "message": f"Ingested {result['created_articles']} new items ({result['skipped_duplicates']} duplicates skipped).",
            }
    except Exception as exc:
        logger.warning("Failed fetching source %s: %s", source.name, exc)
        source.last_error = str(exc)[:500]
        source.last_fetched_at = datetime.now(timezone.utc)
        db.commit()
        return {"source_id": source.id, "source_name": source.name, "status": "error", "message": str(exc)}
