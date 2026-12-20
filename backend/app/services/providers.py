"""
Abstract service provider interfaces for AI, translation, embeddings, TTS,
and object storage.

All providers degrade honestly when credentials or local services (like Ollama)
are not configured — never fabricating fake AI outputs or fake audio files.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from app.core.config import get_settings


@dataclass
class ProviderStatus:
    name: str
    configured: bool
    detail: str


class LLMProvider(ABC):
    @property
    @abstractmethod
    def provider_name(self) -> str: ...

    @abstractmethod
    def is_configured(self) -> bool: ...

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str, *, max_tokens: int = 300) -> str | None: ...


class UnconfiguredLLMProvider(LLMProvider):
    @property
    def provider_name(self) -> str:
        return "none"

    def is_configured(self) -> bool:
        return False

    def generate(self, system_prompt: str, user_prompt: str, *, max_tokens: int = 300) -> str | None:
        return None


class OllamaLLMProvider(LLMProvider):
    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    @property
    def provider_name(self) -> str:
        return f"ollama:{self.model}"

    def is_configured(self) -> bool:
        return bool(self.base_url and self.model)

    def generate(self, system_prompt: str, user_prompt: str, *, max_tokens: int = 300) -> str | None:
        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "stream": False,
                        "options": {"num_predict": max_tokens, "temperature": 0.1},
                    },
                )
                resp.raise_for_status()
                return resp.json().get("message", {}).get("content")
        except Exception:
            return None


class TranslationProvider(ABC):
    @property
    @abstractmethod
    def provider_name(self) -> str: ...

    @abstractmethod
    def is_configured(self) -> bool: ...

    @abstractmethod
    def translate(self, text: str, source_lang: str, target_lang: str) -> str | None: ...


class UnconfiguredTranslationProvider(TranslationProvider):
    @property
    def provider_name(self) -> str:
        return "none"

    def is_configured(self) -> bool:
        return False

    def translate(self, text: str, source_lang: str, target_lang: str) -> str | None:
        return None


class BhashiniTranslationProvider(TranslationProvider):
    """BHASHINI Dhruva inference pipeline adapter (requires BHASHINI_USER_ID + BHASHINI_API_KEY)."""

    def __init__(self, user_id: str | None, api_key: str | None, pipeline_url: str) -> None:
        self.user_id = user_id
        self.api_key = api_key
        self.pipeline_url = pipeline_url

    @property
    def provider_name(self) -> str:
        return "bhashini"

    def is_configured(self) -> bool:
        return bool(self.user_id and self.api_key)

    def translate(self, text: str, source_lang: str, target_lang: str) -> str | None:
        if not self.is_configured():
            return None
        try:
            with httpx.Client(timeout=20.0) as client:
                resp = client.post(
                    self.pipeline_url,
                    headers={"Authorization": self.api_key or "", "Content-Type": "application/json"},
                    json={
                        "pipelineTasks": [
                            {
                                "taskType": "translation",
                                "config": {
                                    "language": {
                                        "sourceLanguage": source_lang,
                                        "targetLanguage": target_lang,
                                    }
                                },
                            }
                        ],
                        "inputData": {"input": [{"source": text}]},
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                return data["pipelineResponse"][0]["output"][0]["target"]
        except Exception:
            return None


class EmbeddingProvider(ABC):
    @property
    @abstractmethod
    def provider_name(self) -> str: ...

    @abstractmethod
    def is_configured(self) -> bool: ...

    @abstractmethod
    def embed(self, text: str) -> list[float] | None: ...


class UnconfiguredEmbeddingProvider(EmbeddingProvider):
    @property
    def provider_name(self) -> str:
        return "none"

    def is_configured(self) -> bool:
        return False

    def embed(self, text: str) -> list[float] | None:
        return None


class TTSProvider(ABC):
    @property
    @abstractmethod
    def provider_name(self) -> str: ...

    @abstractmethod
    def is_configured(self) -> bool: ...

    @abstractmethod
    def synthesize(self, text: str, language: str) -> bytes | None: ...


class UnconfiguredTTSProvider(TTSProvider):
    @property
    def provider_name(self) -> str:
        return "none"

    def is_configured(self) -> bool:
        return False

    def synthesize(self, text: str, language: str) -> bytes | None:
        return None


class StorageProvider(ABC):
    @abstractmethod
    def save_bytes(self, key: str, data: bytes) -> str: ...


class LocalStorageProvider(StorageProvider):
    def __init__(self, base_dir: str) -> None:
        self.base_dir = Path(base_dir)

    def save_bytes(self, key: str, data: bytes) -> str:
        safe_key = key.lstrip("/").replace("..", "")
        dest = self.base_dir / safe_key
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return f"/storage/{safe_key}"


def get_llm_provider() -> LLMProvider:
    settings = get_settings()
    if settings.llm_provider == "ollama":
        return OllamaLLMProvider(settings.ollama_base_url, settings.ollama_model)
    return UnconfiguredLLMProvider()


def get_translation_provider() -> TranslationProvider:
    settings = get_settings()
    if settings.translation_provider == "bhashini":
        return BhashiniTranslationProvider(
            settings.bhashini_user_id, settings.bhashini_api_key, settings.bhashini_pipeline_url
        )
    return UnconfiguredTranslationProvider()


def get_embedding_provider() -> EmbeddingProvider:
    return UnconfiguredEmbeddingProvider()


def get_tts_provider() -> TTSProvider:
    return UnconfiguredTTSProvider()


def get_storage_provider() -> StorageProvider:
    settings = get_settings()
    return LocalStorageProvider(settings.storage_local_dir)


def get_all_provider_statuses() -> dict[str, dict[str, Any]]:
    settings = get_settings()
    llm = get_llm_provider()
    tr = get_translation_provider()
    emb = get_embedding_provider()
    tts = get_tts_provider()
    return {
        "llm": {
            "provider": llm.provider_name,
            "configured": llm.is_configured(),
            "detail": (
                "Ollama configured (local Qwen-compatible endpoint)."
                if llm.is_configured()
                else "Not configured. Set LLM_PROVIDER=ollama and OLLAMA_BASE_URL to enable AI summarization and Ask This News."
            ),
        },
        "translation": {
            "provider": tr.provider_name,
            "configured": tr.is_configured(),
            "detail": (
                "BHASHINI configured."
                if tr.is_configured()
                else "Not configured. Set TRANSLATION_PROVIDER=bhashini with BHASHINI_USER_ID and BHASHINI_API_KEY."
            ),
        },
        "embeddings": {
            "provider": emb.provider_name,
            "configured": emb.is_configured(),
            "detail": "Not configured. Install requirements-prod.txt and set EMBEDDING_PROVIDER=sentence_transformers.",
        },
        "tts": {
            "provider": tts.provider_name,
            "configured": tts.is_configured(),
            "detail": "Not configured. Set TTS_PROVIDER and credentials to generate server-side MP3 audio assets.",
        },
        "storage": {
            "provider": settings.storage_provider,
            "configured": True,
            "detail": f"Using '{settings.storage_provider}' storage backend.",
        },
        "email": {
            "provider": settings.email_provider,
            "configured": settings.email_provider == "smtp" and bool(settings.smtp_host),
            "detail": (
                "SMTP configured."
                if settings.email_provider == "smtp" and settings.smtp_host
                else "Console dev mode (emails are logged, not sent). Configure SMTP settings for production digests."
            ),
        },
    }
