from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.article import Article, ArticleTranslation
from app.models.engagement import AudioAsset
from app.schemas import AudioAssetOut, AudioRequest
from app.services.providers import get_storage_provider, get_tts_provider

router = APIRouter(tags=["Audio"])


@router.post("/news/{article_id}/audio", response_model=AudioAssetOut)
def generate_or_get_audio(
    article_id: int,
    payload: AudioRequest,
    db: Session = Depends(get_db),
):
    """
    On-demand read-aloud audio generator with per-(article, language) caching.
    Returns honest status 'unavailable' when no server TTS provider is configured;
    the frontend also supports optional browser Web Speech API fallback.
    """
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found.")

    cached = (
        db.query(AudioAsset)
        .filter(AudioAsset.article_id == article_id, AudioAsset.language == payload.language, AudioAsset.status == "ready")
        .first()
    )
    if cached:
        return AudioAssetOut(
            article_id=article_id,
            language=cached.language,
            provider=cached.provider,
            status=cached.status,
            public_url=cached.public_url,
            duration_seconds=cached.duration_seconds,
            message="Served from audio cache.",
        )

    tts = get_tts_provider()
    if not tts.is_configured():
        return AudioAssetOut(
            article_id=article_id,
            language=payload.language,
            provider="none",
            status="unavailable",
            public_url=None,
            duration_seconds=None,
            message=(
                "Server-side TTS provider is not configured (TTS_PROVIDER=none). "
                "Use the browser read-aloud button or configure BHASHINI/TTS credentials in .env."
            ),
        )

    text_to_read = f"{article.headline}. {article.summary}"
    if payload.language != article.original_language:
        tr = (
            db.query(ArticleTranslation)
            .filter(ArticleTranslation.article_id == article_id, ArticleTranslation.language == payload.language)
            .first()
        )
        if tr:
            text_to_read = f"{tr.headline}. {tr.summary}"

    audio_bytes = tts.synthesize(text_to_read, payload.language)
    if not audio_bytes:
        return AudioAssetOut(
            article_id=article_id,
            language=payload.language,
            provider=tts.provider_name,
            status="unavailable",
            message="TTS provider failed to synthesize audio.",
        )

    storage = get_storage_provider()
    key = f"audio/{article_id}/{payload.language}.mp3"
    public_url = storage.save_bytes(key, audio_bytes)

    asset = AudioAsset(
        article_id=article_id,
        language=payload.language,
        provider=tts.provider_name,
        storage_key=key,
        public_url=public_url,
        status="ready",
    )
    db.add(asset)
    db.commit()
    return AudioAssetOut(
        article_id=article_id,
        language=payload.language,
        provider=tts.provider_name,
        status="ready",
        public_url=public_url,
        message="Audio generated and cached.",
    )
