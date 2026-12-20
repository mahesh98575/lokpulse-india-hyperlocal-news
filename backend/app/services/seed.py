"""
Idempotent database seed for:
1. Canonical LGD-backed geography (India -> States -> AP Launch Districts -> Mandals/Towns).
2. Permitted news & official government source registry.
3. Clearly labeled DEMO articles (`is_demo=True`) with Telugu translations,
   story timelines, TrustLayer claim-level verification reports, and sample
   civic issues so Phase 1 can be explored end-to-end without fabricating live news.
"""

from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password, normalize_url
from app.models.article import Article, ArticleCorrection, ArticleLocation, ArticleTranslation
from app.models.engagement import LocalIssue
from app.models.location import Location
from app.models.source import NewsSource
from app.models.story import EventSource, NewsEvent, StoryUpdate
from app.models.user import User, UserPreference
from app.models.verification import (
    EditorialReview,
    NewsClaim,
    VerificationEvidence,
    VerificationReport,
)


def _get_or_create_location(db: Session, **kwargs) -> Location:
    existing = db.query(Location).filter(Location.slug == kwargs["slug"]).first()
    if existing:
        return existing
    loc = Location(**kwargs)
    db.add(loc)
    db.flush()
    return loc


def seed_locations(db: Session) -> dict[str, Location]:
    locs: dict[str, Location] = {}

    locs["IN"] = _get_or_create_location(
        db,
        lgd_code="IN",
        slug="india",
        name="India",
        name_te="భారతదేశం",
        level="country",
        iso_code="IN",
        latitude=22.5937,
        longitude=78.9629,
        is_launch_region=True,
        aliases=["Bharat", "India"],
    )

    states = [
        ("28", "andhra-pradesh", "Andhra Pradesh", "ఆంధ్రప్రదేశ్", "IN-AP", 15.9129, 79.7400, True, ["AP", "Seemandhra"]),
        ("36", "telangana", "Telangana", "తెలంగాణ", "IN-TG", 18.1124, 79.0193, False, ["TS", "TG"]),
        ("33", "tamil-nadu", "Tamil Nadu", "తమిళనాడు", "IN-TN", 11.1271, 78.6569, False, ["TN"]),
        ("29", "karnataka", "Karnataka", "కర్ణాటక", "IN-KA", 15.3173, 75.7139, False, ["KA"]),
        ("32", "kerala", "Kerala", "కేరళ", "IN-KL", 10.8505, 76.2711, False, ["KL"]),
        ("27", "maharashtra", "Maharashtra", "మహారాష్ట్ర", "IN-MH", 19.7515, 75.7139, False, ["MH"]),
        ("7", "delhi", "Delhi (NCT)", "ఢిల్లీ", "IN-DL", 28.7041, 77.1025, False, ["New Delhi", "NCT"]),
        ("24", "gujarat", "Gujarat", "గుజరాత్", "IN-GJ", 22.2587, 71.1924, False, ["GJ"]),
        ("19", "west-bengal", "West Bengal", "పశ్చిమ బెంగాల్", "IN-WB", 22.9868, 87.8550, False, ["WB"]),
        ("9", "uttar-pradesh", "Uttar Pradesh", "ఉత్తర ప్రదేశ్", "IN-UP", 26.8467, 80.9462, False, ["UP"]),
        ("8", "rajasthan", "Rajasthan", "రాజస్థాన్", "IN-RJ", 27.0238, 74.2179, False, ["RJ"]),
        ("21", "odisha", "Odisha", "ఒడిశా", "IN-OD", 20.9517, 85.0985, False, ["OD", "Orissa"]),
    ]
    for lgd, slug, name, name_te, iso, lat, lng, launch, aliases in states:
        locs[slug] = _get_or_create_location(
            db,
            lgd_code=lgd,
            slug=slug,
            name=name,
            name_te=name_te,
            level="state",
            iso_code=iso,
            parent_id=locs["IN"].id,
            latitude=lat,
            longitude=lng,
            is_launch_region=launch,
            aliases=aliases,
            metadata_json={"lgd_snapshot": "2024-reference", "boundary_status": "marker_only_no_fabricated_polygon"},
        )

    ap_id = locs["andhra-pradesh"].id

    # Initial launch districts (with verified LGD codes) + key neighboring AP districts
    districts = [
        ("503", "chittoor", "Chittoor", "చిత్తూరు", 13.2160, 79.0970, True, ["Chittoor district", "CTR"], "Rayalaseema"),
        ("752", "tirupati", "Tirupati", "తిరుపతి", 13.6288, 79.4192, True, ["Tirupati district", "TPTY"], "Rayalaseema"),
        ("753", "annamayya", "Annamayya", "అన్నమయ్య", 14.0574, 78.7517, True, ["Annamayya district", "Rayachoty"], "Rayalaseema"),
        ("504", "ysr-kadapa", "YSR Kadapa", "వైఎస్ఆర్ కడప", 14.4673, 78.8242, False, ["Kadapa", "Cuddapah"], "Rayalaseema"),
        ("515", "spsr-nellore", "SPSR Nellore", "ఎస్పీఎస్ఆర్ నెల్లూరు", 14.4426, 79.9865, False, ["Nellore"], "Coastal Andhra"),
        ("502", "ananthapuramu", "Ananthapuramu", "అనంతపురం", 14.6819, 77.6006, False, ["Anantapur"], "Rayalaseema"),
        ("520", "visakhapatnam", "Visakhapatnam", "విశాఖపట్నం", 17.6868, 83.2185, False, ["Vizag"], "Uttarandhra"),
        ("506", "guntur", "Guntur", "గుంటూరు", 16.3067, 80.4365, False, ["Guntur"], "Coastal Andhra"),
        ("749", "ntr", "NTR (Vijayawada)", "ఎన్టీఆర్ (విజయవాడ)", 16.5062, 80.6480, False, ["Vijayawada"], "Coastal Andhra"),
    ]
    for lgd, slug, name, name_te, lat, lng, launch, aliases, region in districts:
        locs[slug] = _get_or_create_location(
            db,
            lgd_code=lgd,
            slug=slug,
            name=name,
            name_te=name_te,
            level="district",
            parent_id=ap_id,
            latitude=lat,
            longitude=lng,
            is_launch_region=launch,
            aliases=aliases,
            metadata_json={"region": region, "lgd_source": "Local Government Directory (lgdirectory.gov.in)"},
        )

    # Verified Chittoor mandals (LGD codes confirmed from public LGD master snapshots)
    chittoor_mandals = [
        ("5421", "chittoor-mandal", "Chittoor", "చిత్తూరు", 13.2172, 79.1003),
        ("5427", "kuppam", "Kuppam", "కుప్పం", 12.7495, 78.3422),
        ("5406", "nagari", "Nagari", "నగరి", 13.3189, 79.5865),
        ("5422", "palamaner", "Palamaner", "పలమనేరు", 13.2000, 78.7500),
        ("5415", "punganur", "Punganur", "పుంగనూరు", 13.3667, 78.5833),
        ("5420", "gangadhara-nellore", "Gangadhara Nellore", "గంగాధర నెల్లూరు", 13.2352, 79.2238),
        ("5429", "bangarupalem", "Bangarupalem", "బంగారుపాళెం", 13.1961, 78.9022),
        ("5410", "puthalapattu", "Puthalapattu", "పూతలపట్టు", 13.3694, 79.1086),
        ("5411", "irala", "Irala", "ఐరాల", 13.3375, 79.0203),
        ("5408", "karvetinagar", "Karvetinagar", "కార్వేటినగరం", 13.4184, 79.4526),
        ("5423", "baireddipalle", "Baireddipalle", "బైరెడ్డిపల్లె", 13.0954, 78.6001),
        ("5426", "gudupalle", "Gudupalle", "గుడుపల్లె", 12.7652, 78.2683),
        ("5428", "ramakuppam", "Ramakuppam", "రామకుప్పం", 12.8712, 78.4143),
        ("5425", "santhipuram", "Santhipuram", "శాంతిపురం", 12.8256, 78.3168),
        ("5431", "gudipala", "Gudipala", "గుడిపాల", 13.1066, 79.1243),
        ("5409", "penumur", "Penumur", "పెనుమూరు", 13.3586, 79.1670),
    ]
    for lgd, slug, name, name_te, lat, lng in chittoor_mandals:
        locs[slug] = _get_or_create_location(
            db,
            lgd_code=lgd,
            slug=slug,
            name=name,
            name_te=name_te,
            level="subdistrict",
            parent_id=locs["chittoor"].id,
            latitude=lat,
            longitude=lng,
            is_launch_region=True,
            aliases=[f"{name} mandal", name],
        )

    # Tirupati mandals & major towns
    tirupati_mandals = [
        (None, "tirupati-urban", "Tirupati Urban", "తిరుపతి అర్బన్", 13.6288, 79.4192),
        (None, "renigunta", "Renigunta", "రేణిగుంట", 13.6500, 79.5167),
        (None, "srikalahasti", "Srikalahasti", "శ్రీకాళహస్తి", 13.7500, 79.7000),
        (None, "chandragiri", "Chandragiri", "చంద్రగిరి", 13.5833, 79.3167),
        (None, "puttur", "Puttur", "పుత్తూరు", 13.4333, 79.5500),
        (None, "naidupeta", "Naidupeta", "నాయుడుపేట", 13.9000, 79.9000),
        (None, "gudur", "Gudur", "గూడూరు", 14.1500, 79.8500),
        (None, "sullurpeta", "Sullurpeta", "సూళ్లూరుపేట", 13.7000, 80.0167),
    ]
    for lgd, slug, name, name_te, lat, lng in tirupati_mandals:
        locs[slug] = _get_or_create_location(
            db,
            lgd_code=lgd,
            slug=slug,
            name=name,
            name_te=name_te,
            level="subdistrict",
            parent_id=locs["tirupati"].id,
            latitude=lat,
            longitude=lng,
            is_launch_region=True,
            aliases=[f"{name} mandal", name],
        )

    # Annamayya mandals & major towns
    annamayya_mandals = [
        (None, "rayachoty", "Rayachoty", "రాయచోటి", 14.0574, 78.7517),
        (None, "madanapalle", "Madanapalle", "మదనపల్లె", 13.5503, 78.5029),
        (None, "pileru", "Pileru", "పీలేరు", 13.6552, 78.9438),
        (None, "gurramkonda", "Gurramkonda", "గుర్రంకొండ", 13.7750, 78.5833),
        (None, "thamballapalle", "Thamballapalle", "తంబళ్లపల్లె", 13.8000, 78.4500),
        (None, "kalakada", "Kalakada", "కలకడ", 13.8250, 78.8000),
        (None, "galiveedu", "Galiveedu", "గాలివీడు", 14.0167, 78.5000),
        (None, "nimmanapalle", "Nimmanapalle", "నిమ్మనపల్లె", 13.5833, 78.6000),
    ]
    for lgd, slug, name, name_te, lat, lng in annamayya_mandals:
        locs[slug] = _get_or_create_location(
            db,
            lgd_code=lgd,
            slug=slug,
            name=name,
            name_te=name_te,
            level="subdistrict",
            parent_id=locs["annamayya"].id,
            latitude=lat,
            longitude=lng,
            is_launch_region=True,
            aliases=[f"{name} mandal", name],
        )

    db.commit()
    return locs


def seed_sources(db: Session, locs: dict[str, Location]) -> dict[str, NewsSource]:
    specs = [
        {
            "name": "Chittoor District Administration (NIC Portal)",
            "domain": "chittoor.ap.gov.in",
            "source_type": "official_gov",
            "feed_url": None,
            "website_url": "https://chittoor.ap.gov.in/",
            "language": "en",
            "coverage_location_id": locs["chittoor"].id,
            "coverage_scope": "district",
            "reuse_permission": "summary_permitted",
            "license_notes": "Government public notice portal. Link back to original official notice; verify specific republication terms before mirroring files.",
            "is_official": True,
            "reliability_tier": "official",
            "fetch_interval_minutes": 60,
        },
        {
            "name": "Tirupati District Administration (NIC Portal)",
            "domain": "tirupati.ap.gov.in",
            "source_type": "official_gov",
            "feed_url": None,
            "website_url": "https://tirupati.ap.gov.in/",
            "language": "en",
            "coverage_location_id": locs["tirupati"].id,
            "coverage_scope": "district",
            "reuse_permission": "summary_permitted",
            "license_notes": "Official district administration portal. Always cite notice number and link to original portal.",
            "is_official": True,
            "reliability_tier": "official",
            "fetch_interval_minutes": 60,
        },
        {
            "name": "Annamayya District Administration (NIC Portal)",
            "domain": "annamayya.ap.gov.in",
            "source_type": "official_gov",
            "feed_url": None,
            "website_url": "https://annamayya.ap.gov.in/",
            "language": "en",
            "coverage_location_id": locs["annamayya"].id,
            "coverage_scope": "district",
            "reuse_permission": "summary_permitted",
            "license_notes": "Official district portal for Annamayya district. Always attribute official press releases.",
            "is_official": True,
            "reliability_tier": "official",
            "fetch_interval_minutes": 60,
        },
        {
            "name": "Press Information Bureau — Andhra Pradesh & National",
            "domain": "pib.gov.in",
            "source_type": "official_gov",
            "feed_url": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
            "website_url": "https://pib.gov.in/",
            "language": "en",
            "coverage_location_id": locs["IN"].id,
            "coverage_scope": "national",
            "reuse_permission": "summary_permitted",
            "license_notes": "Official Government of India RSS feed. Store concise summaries with direct attribution and link to PIB release.",
            "is_official": True,
            "reliability_tier": "official",
            "fetch_interval_minutes": 30,
        },
        {
            "name": "The Hindu — Andhra Pradesh (Metadata RSS)",
            "domain": "thehindu.com",
            "source_type": "rss",
            "feed_url": "https://www.thehindu.com/news/national/andhra-pradesh/feeder/default.rss",
            "website_url": "https://www.thehindu.com/news/national/andhra-pradesh/",
            "language": "en",
            "coverage_location_id": locs["andhra-pradesh"].id,
            "coverage_scope": "state",
            "reuse_permission": "metadata_and_link_only",
            "license_notes": "Copyrighted publisher feed. Store headline metadata, brief excerpt where permitted, and link directly to original article. Do not scrape full text or photos.",
            "is_official": False,
            "reliability_tier": "established",
            "fetch_interval_minutes": 20,
        },
        {
            "name": "Demo Seed Publisher (Sample Data Only)",
            "domain": "demo.lokpulse.local",
            "source_type": "official_gov",
            "feed_url": None,
            "website_url": "https://demo.lokpulse.local/",
            "language": "en",
            "coverage_location_id": locs["chittoor"].id,
            "coverage_scope": "district",
            "reuse_permission": "public_domain",
            "license_notes": "SYNTHETIC DEMO SOURCE created strictly for local Phase 1 evaluation. Not a live news publisher.",
            "is_official": False,
            "reliability_tier": "regional",
            "fetch_interval_minutes": 1440,
            "is_active": False,
        },
    ]

    out: dict[str, NewsSource] = {}
    for spec in specs:
        existing = db.query(NewsSource).filter(NewsSource.name == spec["name"]).first()
        if existing:
            out[spec["domain"]] = existing
            continue
        src = NewsSource(**spec)
        db.add(src)
        db.flush()
        out[spec["domain"]] = src
    db.commit()
    return out


def seed_bootstrap_admin(db: Session, locs: dict[str, Location]) -> None:
    settings = get_settings()
    existing = db.query(User).filter(User.email == settings.bootstrap_admin_email.lower()).first()
    if existing:
        return
    admin = User(
        email=settings.bootstrap_admin_email.lower(),
        full_name="Editorial Lead (Dev)",
        password_hash=hash_password(settings.bootstrap_admin_password),
        role="admin",
        is_active=True,
        is_email_verified=True,
        onboarding_completed=True,
    )
    db.add(admin)
    db.flush()
    db.add(
        UserPreference(
            user_id=admin.id,
            preferred_language="en",
            home_state_id=locs["andhra-pradesh"].id,
            home_district_id=locs["chittoor"].id,
            preferred_categories=["government", "education", "agriculture", "public_infrastructure"],
        )
    )
    db.commit()


def seed_demo_content(db: Session, locs: dict[str, Location], sources: dict[str, NewsSource]) -> None:
    """
    Creates clearly flagged DEMO articles (`is_demo=True`), Telugu translations,
    clustered story timelines, TrustLayer verification reports, and civic issues.
    """
    settings = get_settings()
    if not settings.seed_demo_data:
        return

    demo_src = sources["demo.lokpulse.local"]
    now = datetime.now(timezone.utc)

    # Create a clustered story event for Chittoor drinking water & canal upgrade
    event_slug = "demo-chittoor-drinking-water-upgrade"
    water_event = db.query(NewsEvent).filter(NewsEvent.slug == event_slug).first()
    if not water_event:
        water_event = NewsEvent(
            slug=event_slug,
            title="[DEMO] Chittoor Urban Drinking Water Pipeline Upgrade",
            title_te="[డెమో] చిత్తూరు పట్టణ త్రాగునీటి పైప్‌లైన్ ఆధునీకరణ",
            summary="Illustrative demo timeline tracking planning, DPR approval, and phased ward-level pipeline works in Chittoor.",
            summary_te="చిత్తూరులో త్రాగునీటి పైప్‌లైన్ పనుల ప్రణాళిక, డీపీఆర్ ఆమోదం మరియు వార్డు వారీ దశలవారీ పనులను వివరించే నమూనా కాలక్రమం.",
            primary_location_id=locs["chittoor"].id,
            category="public_infrastructure",
            status="ongoing",
            is_demo=True,
        )
        db.add(water_event)
        db.flush()
        db.add_all(
            [
                StoryUpdate(
                    event_id=water_event.id,
                    title="Initial survey completed across core wards",
                    title_te="ప్రధాన వార్డులలో ప్రాథమిక సర్వే పూర్తి",
                    details="Sample timeline entry illustrating how earlier milestones are separated from new developments.",
                    details_te="పాత మైలురాళ్లను కొత్త అప్‌డేట్‌ల నుంచి ఎలా వేరుచేసి చూపిస్తామో తెలిపే నమూనా అప్‌డేట్.",
                    update_type="initial",
                    source_name="Demo Municipal Notice",
                    source_url="https://demo.lokpulse.local/water-survey",
                    occurred_at=now - timedelta(days=5),
                ),
                StoryUpdate(
                    event_id=water_event.id,
                    title="Phased feeder-line work schedule published",
                    title_te="దశలవారీ ఫీడర్ లైన్ పనుల షెడ్యూల్ విడుదల",
                    details="Illustrative update detailing temporary timing changes for selected Chittoor wards during testing.",
                    details_te="పరీక్షల సమయంలో ఎంపిక చేసిన చిత్తూరు వార్డులలో నీటి సరఫరా సమయ మార్పుల నమూనా వివరాలు.",
                    update_type="official_update",
                    source_name="Demo District Engineering Desk",
                    source_url="https://demo.lokpulse.local/water-schedule",
                    occurred_at=now - timedelta(hours=6),
                ),
            ]
        )

    demo_articles = [
        {
            "url": "https://demo.lokpulse.local/chittoor-water-pipeline-phase-2",
            "headline": "[DEMO] Chittoor municipal feeder-line testing scheduled for western wards",
            "summary": "This is a clearly labeled DEMO sample article. It demonstrates how district-specific infrastructure updates appear with location tags, concise summaries, publisher attribution, and timeline links for Chittoor readers. Replace with verified live feeds in production.",
            "te_headline": "[డెమో] చిత్తూరు పశ్చిమ వార్డులలో త్రాగునీటి ఫీడర్ లైన్ పరీక్షల షెడ్యూల్",
            "te_summary": "ఇది స్పష్టంగా గుర్తించిన డెమో నమూనా వార్త. చిత్తూరు పాఠకులకు స్థానం ట్యాగ్‌లు, సంక్షిప్త సారాంశం, ప్రచురణకర్త క్రెడిట్ మరియు కాలక్రమ లింకులతో జిల్లా స్థాయి మౌలిక సదుపాయాల అప్‌డేట్‌లు ఎలా కనిపిస్తాయో ఇది చూపిస్తుంది.",
            "category": "public_infrastructure",
            "content_kind": "gov_notice",
            "verification_status": "officially_confirmed",
            "editorial_status": "published",
            "is_sensitive": False,
            "location": locs["chittoor"],
            "subdistrict": locs["chittoor-mandal"],
            "event": water_event,
            "hours_ago": 3,
            "claims": [
                ("Feeder-line pressure testing covers western municipal wards (demo claim).", "confirmed", "Cross-checked with sample municipal engineering notice."),
                ("Exact completion date for Phase 3 distribution network.", "unverified", "Not yet stated in the sample notice."),
            ],
            "impact": {
                "confirmed_local_impact": "Demo example: Residents in western wards may experience brief morning schedule adjustments during testing.",
                "potential_impact": "Demo example: Improved evening water pressure once upgrades conclude.",
                "unknowns": "Final restoration timings depend on valve inspection outcomes.",
            },
        },
        {
            "url": "https://demo.lokpulse.local/chittoor-mango-cold-storage-advisory",
            "headline": "[DEMO] Agriculture advisory highlights mango post-harvest handling in Bangarupalem belt",
            "summary": "Clearly labeled DEMO record demonstrating agriculture intelligence for Chittoor farmers. Outlines grading, crate ventilation, and direct market documentation practices without fabricating live mandi prices or active government subsidies.",
            "te_headline": "[డెమో] బంగారుపాళెం ప్రాంతంలో మామిడి కోత అనంతర జాగ్రత్తలపై వ్యవసాయ సూచన",
            "te_summary": "చిత్తూరు రైతుల కోసం వ్యవసాయ సమాచారం ఎలా ప్రదర్శించబడుతుందో చూపించే డెమో నమూనా వార్త. గ్రేడింగ్, క్రేట్ వెంటిలేషన్ మరియు మార్కెట్ డాక్యుమెంటేషన్ పద్ధతులను వివరిస్తుంది.",
            "category": "agriculture",
            "content_kind": "agriculture",
            "verification_status": "corroborated",
            "editorial_status": "published",
            "is_sensitive": False,
            "location": locs["chittoor"],
            "subdistrict": locs["bangarupalem"],
            "event": None,
            "hours_ago": 7,
            "claims": [
                ("Post-harvest cooling slows ripening loss in Totapuri and Alphonso crates (demo agricultural guidance).", "confirmed", "Consistent with general horticulture guidance."),
            ],
            "impact": {
                "confirmed_local_impact": "Demo example: Useful checklist for mango growers preparing dispatches from Bangarupalem and Palamaner belts.",
                "potential_impact": "Lower spoilage losses during long-distance transport.",
                "unknowns": "Seasonal market rates vary daily — check official e-NAM/market yard bulletins.",
            },
        },
        {
            "url": "https://demo.lokpulse.local/kuppam-skill-hub-education-batch",
            "headline": "[DEMO] Kuppam regional skill centre opens registration guide for electronics & digital tracks",
            "summary": "DEMO sample item illustrating education and employment cards in Chittoor district. Shows how eligibility checklists, document links, and official notice tags help students locate verified training opportunities without hype.",
            "te_headline": "[డెమో] కుప్పం ప్రాంతీయ నైపుణ్య కేంద్రంలో ఎలక్ట్రానిక్స్ & డిజిటల్ కోర్సుల నమోదు మార్గదర్శి",
            "te_summary": "చిత్తూరు జిల్లాలో విద్య మరియు ఉపాధి వార్తా కార్డులు ఎలా కనిపిస్తాయో చూపించే డెమో నమూనా వార్త. అర్హత వివరాలు మరియు అధికారిక నోటీసు ట్యాగ్‌లను చూపిస్తుంది.",
            "category": "education",
            "content_kind": "scholarship",
            "verification_status": "partially_verified",
            "editorial_status": "published",
            "is_sensitive": False,
            "location": locs["chittoor"],
            "subdistrict": locs["kuppam"],
            "event": None,
            "hours_ago": 12,
            "claims": [
                ("Short-term electronics assembly track accepts ITI and diploma applicants (demo claim).", "confirmed", "Matches demo brochure."),
                ("Stipend amount for hostel trainees.", "unverified", "Awaiting official department circular."),
            ],
            "impact": {
                "confirmed_local_impact": "Demo example: Final-year students in Kuppam, Gudupalle, and Santhipuram mandals can bookmark application deadlines.",
                "potential_impact": "Local manufacturing placement linkages.",
                "unknowns": "Exact seat matrix and stipend rules pending final notification.",
            },
        },
        {
            "url": "https://demo.lokpulse.local/chittoor-tech-broadband-schools",
            "headline": "[DEMO] District digital classroom connectivity audit planned across Nagari & Palamaner",
            "summary": "DEMO sample article showcasing technology coverage at mandal level. Tracks uptime audits, local language learning tools, and maintenance contacts for government schools while linking to official verification sources.",
            "te_headline": "[డెమో] నగరి, పలమనేరు ప్రాంతాల్లో డిజిటల్ తరగతి గదుల కనెక్టివిటీ సమీక్ష",
            "te_summary": "మండల స్థాయిలో టెక్నాలజీ కవరేజ్ ఎలా చూపించబడుతుందో వివరించే డెమో నమూనా వార్త. ప్రభుత్వ పాఠశాలల్లో ఇంటర్నెట్ నాణ్యత మరియు స్థానిక భాషా బోధన సాధనాలపై దృష్టి సారిస్తుంది.",
            "category": "technology",
            "content_kind": "news",
            "verification_status": "unverified",
            "editorial_status": "published",
            "is_sensitive": False,
            "location": locs["chittoor"],
            "subdistrict": locs["nagari"],
            "event": None,
            "hours_ago": 19,
            "claims": [
                ("Connectivity audit lists uptime targets across rural schools (demo claim).", "unverified", "Single demo entry awaiting district education office confirmation."),
            ],
            "impact": {
                "confirmed_local_impact": "Demo example: Illustrates 'Unverified' transparent badge — unverified does not mean false.",
                "potential_impact": "Faster repair turnaround for smart classroom fiber links.",
                "unknowns": "Participating school list is not yet published.",
            },
        },
        {
            "url": "https://demo.lokpulse.local/tirupati-renigunta-rail-transit-note",
            "headline": "[DEMO] Tirupati–Renigunta commuter corridor accessibility review highlighted in mobility brief",
            "summary": "DEMO sample record for Tirupati district (LGD 752). Demonstrates how cross-district infrastructure updates link cleanly with neighboring Chittoor and Annamayya readers via related regional news cards.",
            "te_headline": "[డెమో] తిరుపతి–రేణిగుంట ప్రయాణికుల కారిడార్ సౌకర్యాల సమీక్ష",
            "te_summary": "తిరుపతి జిల్లా (LGD 752) కోసం రూపొందించిన డెమో నమూనా వార్త. చిత్తూరు మరియు అన్నమయ్య పాఠకులకు సంబంధిత ప్రాంతీయ వార్తలు ఎలా లింక్ అవుతాయో ఇది చూపిస్తుంది.",
            "category": "public_infrastructure",
            "content_kind": "infrastructure",
            "verification_status": "corroborated",
            "editorial_status": "published",
            "is_sensitive": False,
            "location": locs["tirupati"],
            "subdistrict": locs["renigunta"],
            "event": None,
            "hours_ago": 5,
            "claims": [
                ("Interchange signage upgrades focus on multilingual Telugu, English, and Hindi panels (demo claim).", "confirmed", "Corroborated across two sample briefs."),
            ],
            "impact": {
                "confirmed_local_impact": "Demo example: Relevant to daily rail commuters traveling between Tirupati, Renigunta, and Chittoor.",
                "potential_impact": "Clearer platform guidance during peak festival travel.",
                "unknowns": "Detailed budget allocation not cited in demo text.",
            },
        },
        {
            "url": "https://demo.lokpulse.local/annamayya-madanapalle-horticulture-solar",
            "headline": "[DEMO] Annamayya growers explore solar-assisted packhouse pilots near Madanapalle",
            "summary": "DEMO sample record for Annamayya district (LGD 753). Illustrates environment and agriculture tagging, bilingual Telugu support, and transparent claim separation in the TrustLayer panel.",
            "te_headline": "[డెమో] మదనపల్లె సమీపంలో సౌరశక్తి ఆధారిత ప్యాక్‌హౌస్ ప్రయోగాలపై రైతుల ఆసక్తి",
            "te_summary": "అన్నమయ్య జిల్లా (LGD 753) కోసం డెమో నమూనా వార్త. పర్యావరణం మరియు వ్యవసాయ ట్యాగింగ్, తెలుగు అనువాద మద్దతు మరియు TrustLayer ప్యానెల్ వివరాలను చూపిస్తుంది.",
            "category": "environment",
            "content_kind": "agriculture",
            "verification_status": "partially_verified",
            "editorial_status": "published",
            "is_sensitive": False,
            "location": locs["annamayya"],
            "subdistrict": locs["madanapalle"],
            "event": None,
            "hours_ago": 9,
            "claims": [
                ("Solar cold-room pilot targets perishable tomato storage (demo claim).", "confirmed", "Described in demo project note."),
                ("Per-quintal operating cost reduction.", "unverified", "Field trial data not yet published."),
            ],
            "impact": {
                "confirmed_local_impact": "Demo example: Shows how Annamayya district updates sit side by side with Chittoor and Tirupati.",
                "potential_impact": "Reduced diesel backup usage at packhouses.",
                "unknowns": "Long-term maintenance economics remain unconfirmed.",
            },
        },
        {
            "url": "https://demo.lokpulse.local/chittoor-sports-intermandal-kabaddi",
            "headline": "[DEMO] Chittoor district youth sports calendar lists inter-mandal kabaddi & athletics trials",
            "summary": "DEMO sample article representing local sports coverage for students and clubs across Chittoor district. Keeps headlines factual and non-sensational with clear event attribution placeholders.",
            "te_headline": "[డెమో] చిత్తూరు జిల్లా యువజన క్రీడా క్యాలెండర్‌లో అంతర్-మండల కబడ్డీ, అథ్లెటిక్స్ ట్రయల్స్",
            "te_summary": "చిత్తూరు జిల్లాలోని విద్యార్థులు మరియు క్రీడా సంఘాల కోసం స్థానిక క్రీడా వార్తలు ఎలా ఉంటాయో చూపే డెమో నమూనా వార్త.",
            "category": "sports",
            "content_kind": "news",
            "verification_status": "unverified",
            "editorial_status": "published",
            "is_sensitive": False,
            "location": locs["chittoor"],
            "subdistrict": locs["palamaner"],
            "event": None,
            "hours_ago": 15,
            "claims": [
                ("Under-19 trials planned at mandal stadium grounds (demo claim).", "unverified", "Sample item pending official sports authority schedule."),
            ],
            "impact": {
                "confirmed_local_impact": "Demo example: School teams in Palamaner and Chittoor mandals can track registration dates.",
                "potential_impact": "Selection opportunities for state-level tournaments.",
                "unknowns": "Venue confirmation pending.",
            },
        },
        {
            "url": "https://demo.lokpulse.local/chittoor-editorial-hold-sensitive-example",
            "headline": "[DEMO] Sensitive health alert example routed to editorial hold queue",
            "summary": "DEMO item intentionally marked `hold_for_review` to demonstrate deterministic backend publishing rules. Sensitive claims involving public health outbreaks, crime, or elections are NEVER auto-published without human editorial review.",
            "te_headline": "[డెమో] ఎడిటోరియల్ సమీక్ష కోసం నిలిపివేసిన సున్నితమైన ఆరోగ్య వార్త నమూనా",
            "te_summary": "ప్రభుత్వ ఆరోగ్య హెచ్చరికలు, నేరాలు లేదా ఎన్నికలకు సంబంధించిన సున్నితమైన వార్తలను మానవ సమీక్ష లేకుండా ఆటోమేటిక్‌గా ప్రచురించమని చూపే డెమో నమూనా.",
            "category": "health",
            "content_kind": "news",
            "verification_status": "disputed",
            "editorial_status": "hold_for_review",
            "is_sensitive": True,
            "location": locs["chittoor"],
            "subdistrict": locs["chittoor-mandal"],
            "event": None,
            "hours_ago": 2,
            "claims": [
                ("Unconfirmed social-media rumor regarding seasonal fever spike (demo claim).", "disputed", "Held by backend editorial rules pending official DMHO bulletin."),
            ],
            "impact": {
                "confirmed_local_impact": "Not published to public feed until reviewed by an editor.",
                "potential_impact": "Demonstrates sensitive-story editorial workflow.",
                "unknowns": "Awaiting official district medical officer statement.",
            },
        },
    ]

    for item in demo_articles:
        canonical = normalize_url(item["url"])
        if db.query(Article.id).filter(Article.canonical_url == canonical).first():
            continue

        article = Article(
            source_id=demo_src.id,
            event_id=item["event"].id if item["event"] else None,
            canonical_url=canonical,
            original_url=item["url"],
            original_language="en",
            headline=item["headline"],
            summary=item["summary"],
            category=item["category"],
            content_kind=item["content_kind"],
            verification_status=item["verification_status"],
            editorial_status=item["editorial_status"],
            is_sensitive=item["is_sensitive"],
            is_demo=True,
            publisher_name="Demo Sample Data (Not Live News)",
            published_at=now - timedelta(hours=item["hours_ago"]),
            impact_summary_json=item["impact"],
            entities_json={"demo": True},
        )
        db.add(article)
        db.flush()

        # Assign district + subdistrict canonical LGD locations
        db.add(
            ArticleLocation(
                article_id=article.id,
                location_id=item["location"].id,
                relation_type="primary_event",
                confidence=1.0,
                needs_review=False,
            )
        )
        if item["subdistrict"]:
            db.add(
                ArticleLocation(
                    article_id=article.id,
                    location_id=item["subdistrict"].id,
                    relation_type="primary_event",
                    confidence=0.95,
                    needs_review=False,
                )
            )

        # Telugu translation as a separate record (never duplicating Article)
        db.add(
            ArticleTranslation(
                article_id=article.id,
                language="te",
                headline=item["te_headline"],
                summary=item["te_summary"],
                impact_summary_json={},
                provider="demo_curated",
                is_verified=False,
            )
        )

        # Verification Report + Claims + Evidence
        report = VerificationReport(
            article_id=article.id,
            status=item["verification_status"],
            independent_source_count=2 if item["verification_status"] == "corroborated" else 1,
            methodology_note=(
                "DEMO TrustLayer breakdown illustrating claim-level verification. "
                "No opaque AI truth score is used; every status links to its supporting evidence and unresolved questions."
            ),
            unresolved_questions="Live publisher sources must be connected in Editorial Admin to run real cross-source verification.",
            verified_at=now - timedelta(hours=1),
        )
        db.add(report)
        db.flush()

        for claim_text, c_status, note in item["claims"]:
            claim = NewsClaim(
                article_id=article.id,
                claim_text=claim_text,
                claim_status=c_status,
                notes=note,
            )
            db.add(claim)
            db.flush()
            db.add(
                VerificationEvidence(
                    report_id=report.id,
                    claim_id=claim.id,
                    source_name="Demo Evidence Record",
                    source_url=item["url"],
                    stance="contradicts" if c_status == "disputed" else "supports",
                    excerpt=note,
                    is_official=1 if item["verification_status"] == "officially_confirmed" else 0,
                )
            )

        if item["event"]:
            db.add(
                EventSource(
                    event_id=item["event"].id,
                    source_id=demo_src.id,
                    article_id=article.id,
                    source_url=item["url"],
                )
            )

        if item["editorial_status"] == "hold_for_review":
            db.add(
                EditorialReview(
                    article_id=article.id,
                    decision="hold_for_review",
                    rationale="Automated sensitivity rule flagged health/disputed keyword for mandatory editor review.",
                    previous_status="ingested",
                    new_status="hold_for_review",
                )
            )

        if item["url"].endswith("chittoor-water-pipeline-phase-2"):
            db.add(
                ArticleCorrection(
                    article_id=article.id,
                    field_changed="summary",
                    previous_value="Original demo draft stated all wards would be affected simultaneously.",
                    new_value=item["summary"],
                    reason="Clarified that demo scenario covers phased western-ward testing only — illustrating immutable correction history.",
                )
            )

    # Seed sample civic issues (clearly marked is_demo=True)
    if db.query(LocalIssue).count() == 0:
        db.add_all(
            [
                LocalIssue(
                    location_id=locs["chittoor"].id,
                    category="roads",
                    title="[DEMO] Streetlight & patchwork request near Gandhi Road junction",
                    description="Sample moderated civic issue showing how residents report infrastructure problems without naming private individuals.",
                    status="acknowledged",
                    is_demo=True,
                ),
                LocalIssue(
                    location_id=locs["tirupati"].id,
                    category="water",
                    title="[DEMO] Overhead tank valve inspection scheduled in Ward 14",
                    description="Illustrative sample tracking item demonstrating public-utility status updates.",
                    status="in_progress",
                    is_demo=True,
                ),
            ]
        )

    db.commit()


def run_seed(db: Session) -> None:
    locs = seed_locations(db)
    sources = seed_sources(db, locs)
    seed_bootstrap_admin(db, locs)
    seed_demo_content(db, locs, sources)
