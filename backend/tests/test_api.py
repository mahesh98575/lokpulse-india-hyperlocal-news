import os
import tempfile
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import get_db
from app.core.security import normalize_url, sanitize_untrusted_text, validate_safe_external_url
from app.main import app
from app.models import Base
from app.models.source import NewsSource
from app.pipeline.graph import run_article_pipeline
from app.services.ingestion import ingest_feed_xml
from app.services.seed import run_seed


@pytest.fixture(scope="module")
def test_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    run_seed(db)

    def override_get_db():
        s = TestingSessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = override_get_db
    yield db
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()
    if os.path.exists(path):
        os.unlink(path)


@pytest.fixture(scope="module")
def client(test_db):
    return TestClient(app)


def test_health_endpoint(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["database_connected"] is True
    assert "providers" in data


def test_security_ssrf_and_url_normalization():
    # URL normalization strips UTM and fragments
    assert normalize_url("https://Example.com/news/story/?utm_source=x&fbclid=y#top") == "https://example.com/news/story"

    # SSRF rejects localhost, private IPs, and non-HTTP schemes
    for bad in [
        "http://127.0.0.1/admin",
        "http://localhost:8000/api/v1/health",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.1/internal",
        "file:///etc/passwd",
        "javascript:alert(1)",
    ]:
        with pytest.raises(ValueError):
            validate_safe_external_url(bad, resolve_dns=False)

    # HTML / script sanitization
    cleaned = sanitize_untrusted_text("Hello <script>alert(1)</script><b>Chittoor</b>!")
    assert "<script>" not in cleaned
    assert "alert(1)" not in cleaned
    assert "Chittoor" in cleaned


def test_auth_onboarding_and_chittoor_feed(client):
    # Register new reader
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "karthik@example.com", "full_name": "Karthik", "password": "StrongPassword!123"},
    )
    assert r.status_code == 201
    auth = r.json()
    token = auth["access_token"]
    refresh = auth["refresh_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Duplicate register blocked
    dup = client.post(
        "/api/v1/auth/register",
        json={"email": "karthik@example.com", "full_name": "Karthik", "password": "StrongPassword!123"},
    )
    assert dup.status_code == 409

    # Bad password rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "karthik@example.com", "password": "wrong"},
    )
    assert bad_login.status_code == 401

    # Fetch AP & Chittoor LGD locations
    states = client.get("/api/v1/locations/states").json()
    ap = next(s for s in states if s["slug"] == "andhra-pradesh")
    assert ap["lgd_code"] == "28"

    districts = client.get(f"/api/v1/locations/states/{ap['id']}/districts").json()
    chittoor = next(d for d in districts if d["slug"] == "chittoor")
    assert chittoor["lgd_code"] == "503"

    # Complete explicit onboarding for Chittoor + Telugu
    pref = client.patch(
        "/api/v1/users/preferences",
        headers=headers,
        json={
            "preferred_language": "te",
            "home_state_id": ap["id"],
            "home_district_id": chittoor["id"],
            "preferred_categories": ["education", "agriculture"],
            "complete_onboarding": True,
        },
    )
    assert pref.status_code == 200
    assert pref.json()["preferred_language"] == "te"
    assert pref.json()["home_district"]["slug"] == "chittoor"

    # Personalized Chittoor Telugu feed
    feed = client.get("/api/v1/news?lang=te&personalized=true", headers=headers)
    assert feed.status_code == 200
    items = feed.json()["items"]
    assert len(items) >= 3
    assert any("చిత్తూరు" in item["headline"] for item in items)

    # Reader cannot access editorial queue (403)
    forbid = client.get("/api/v1/editorial/queue", headers=headers)
    assert forbid.status_code == 403

    # Bookmark CRUD
    art_id = items[0]["id"]
    assert client.post("/api/v1/bookmarks", headers=headers, json={"article_id": art_id}).status_code == 201
    bms = client.get("/api/v1/bookmarks?lang=en", headers=headers).json()
    assert any(b["article_id"] == art_id for b in bms)
    assert client.delete(f"/api/v1/bookmarks/{art_id}", headers=headers).status_code == 200

    # Refresh token rotation
    ref_res = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert ref_res.status_code == 200
    new_access = ref_res.json()["access_token"]

    # Logout
    assert client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {new_access}"}).status_code == 200


def test_verification_report_and_ask_this_news(client):
    items = client.get("/api/v1/news/district/chittoor?lang=en").json()["items"]
    assert len(items) >= 1
    art_id = items[0]["id"]

    # TrustLayer verification report
    rep = client.get(f"/api/v1/news/{art_id}/verification")
    assert rep.status_code == 200
    assert len(rep.json()["claims"]) >= 1

    # Ask This News — ungrounded question must say evidence is insufficient
    ask_miss = client.post(
        f"/api/v1/news/{art_id}/ask",
        json={"question": "What was the exact astronaut launch time on Mars?"},
    )
    assert ask_miss.status_code == 200
    assert ask_miss.json()["grounded"] is False

    # Audio endpoint reports honestly when TTS is unconfigured
    audio = client.post(f"/api/v1/news/{art_id}/audio", json={"language": "te"})
    assert audio.status_code == 200
    assert audio.json()["status"] == "unavailable"


def test_rss_ingestion_dedup_and_pipeline_rules(test_db):
    src = test_db.query(NewsSource).filter(NewsSource.domain == "pib.gov.in").first()
    rss_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0"><channel><title>Test Feed</title>
      <item>
        <title>New horticulture training camp announced in Chittoor for mango growers</title>
        <link>https://pib.gov.in/test-chittoor-mango-2026?utm_source=rss</link>
        <description>Farmers in Chittoor district receive practical crop grading workshops.</description>
        <pubDate>Sat, 19 Dec 2026 08:00:00 GMT</pubDate>
      </item>
      <item>
        <title>Police arrest accused in Tirupati fraud case</title>
        <link>https://pib.gov.in/test-sensitive-crime-2026</link>
        <description>Preliminary investigation underway regarding alleged financial scam.</description>
        <pubDate>Sat, 19 Dec 2026 09:00:00 GMT</pubDate>
      </item>
    </channel></rss>"""

    res1 = ingest_feed_xml(test_db, src, rss_xml)
    assert res1["created_articles"] == 2
    assert res1["skipped_duplicates"] == 0

    # Re-ingest same XML -> deduplicated via normalized URL
    res2 = ingest_feed_xml(test_db, src, rss_xml)
    assert res2["created_articles"] == 0
    assert res2["skipped_duplicates"] == 2

    # Pipeline holds sensitive crime story for editorial review
    sensitive_state = run_article_pipeline(
        {
            "headline": "Police arrest suspect in Chittoor theft allegation",
            "summary": "Investigation ongoing.",
            "source_is_official": False,
            "locations_catalog": [{"id": 1, "name": "Chittoor", "level": "district", "aliases": []}],
        }
    )
    assert sensitive_state["is_sensitive"] is True
    assert sensitive_state["editorial_status"] == "hold_for_review"
    assert sensitive_state["category"] == "crime"


def test_editor_authorization_and_audit(client):
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "editor@lokpulse.example", "password": "ChangeMeInDev!2026"},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    queue = client.get("/api/v1/editorial/queue", headers=headers)
    assert queue.status_code == 200
    assert len(queue.json()) >= 1

    held_id = queue.json()[0]["id"]
    dec = client.post(
        f"/api/v1/editorial/articles/{held_id}/decision",
        headers=headers,
        json={"decision": "request_evidence", "rationale": "Awaiting official district medical officer bulletin."},
    )
    assert dec.status_code == 200
    assert dec.json()["new_status"] == "needs_evidence"

    audit = client.get("/api/v1/editorial/audit-log", headers=headers)
    assert audit.status_code == 200
    assert len(audit.json()) >= 1


def test_missing_resources_return_404(client):
    assert client.get("/api/v1/news/999999").status_code == 404
    assert client.get("/api/v1/locations/districts/nonexistent-district").status_code == 404
    assert client.get("/api/v1/stories/999999").status_code == 404


def test_security_headers_and_production_secret_guard(client):
    r = client.get("/api/v1/health")
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.headers.get("x-frame-options") == "DENY"
    assert r.headers.get("referrer-policy") == "strict-origin-when-cross-origin"

    from app.core.config import Settings
    bad_prod = Settings(environment="production", secret_key="dev-only-insecure-change-me-before-production-000000000000")
    with pytest.raises(RuntimeError):
        bad_prod.validate_runtime_security()


def test_content_hash_dedup_across_different_urls(test_db):
    src = test_db.query(NewsSource).filter(NewsSource.domain == "pib.gov.in").first()
    rss_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0"><channel><title>Mirror Feed</title>
      <item>
        <title>New horticulture training camp announced in Chittoor for mango growers</title>
        <link>https://pib.gov.in/different-mirror-url-2026</link>
        <description>Farmers in Chittoor district receive practical crop grading workshops.</description>
        <pubDate>Sat, 19 Dec 2026 10:00:00 GMT</pubDate>
      </item>
    </channel></rss>"""
    res = ingest_feed_xml(test_db, src, rss_xml)
    assert res["created_articles"] == 0
    assert res["skipped_duplicates"] == 1


def test_lgd_hierarchy_validation_issues_moderation_and_notifications(client):
    # Register reader
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "audit-reader@example.com", "full_name": "Audit Reader", "password": "StrongPassword!123"},
    )
    assert r.status_code == 201
    reader_headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

    states = client.get("/api/v1/locations/states").json()
    ap = next(s for s in states if s["slug"] == "andhra-pradesh")
    tn = next(s for s in states if s["slug"] == "tamil-nadu")
    chittoor = next(d for d in client.get(f"/api/v1/locations/states/{ap['id']}/districts").json() if d["slug"] == "chittoor")

    # Mismatched state (Tamil Nadu) + district (Chittoor) must fail with 400
    bad_pref = client.patch(
        "/api/v1/users/preferences",
        headers=reader_headers,
        json={"home_state_id": tn["id"], "home_district_id": chittoor["id"]},
    )
    assert bad_pref.status_code == 400

    # Reader submits civic issue -> enters pending_moderation
    iss = client.post(
        "/api/v1/issues",
        headers=reader_headers,
        json={
            "location_id": chittoor["id"],
            "category": "water",
            "title": "Demo audit water leak check",
            "description": "Public junction pipe inspection requested for Ward 4.",
        },
    )
    assert iss.status_code == 201
    issue_id = iss.json()["id"]
    assert iss.json()["status"] == "pending_moderation"

    # Reader sees own issue, cannot list global pending moderation queue
    assert len(client.get("/api/v1/issues/mine", headers=reader_headers).json()) == 1
    assert client.get("/api/v1/issues/pending", headers=reader_headers).status_code == 403

    # Editor sees pending issue and approves it
    ed_login = client.post("/api/v1/auth/login", json={"email": "editor@lokpulse.example", "password": "ChangeMeInDev!2026"})
    ed_headers = {"Authorization": f"Bearer {ed_login.json()['access_token']}"}
    pending = client.get("/api/v1/issues/pending", headers=ed_headers).json()
    assert any(i["id"] == issue_id for i in pending)
    mod = client.post(f"/api/v1/issues/{issue_id}/moderate?new_status=open", headers=ed_headers)
    assert mod.status_code == 200

    # Notifications endpoint works cleanly (empty list for new user)
    notif = client.get("/api/v1/notifications", headers=reader_headers)
    assert notif.status_code == 200
    assert notif.json() == []

