from __future__ import annotations

import os

from es_app.errors import AppError
from es_app.speech.models import PronunciationScore


class CloudPronunciationEngine:
    """Optional cloud fallback. Stub until Azure mapping lands — never healthy."""

    engine_id = "cloud_azure"

    def __init__(self, api_key: str | None = None):
        self._api_key = (api_key or os.environ.get("SPEECH_AZURE_SPEECH_KEY") or "").strip()

    def health_check(self) -> bool:
        # Key alone does not mean evaluate works; keep unhealthy until implemented.
        return False

    def evaluate(
        self, word: str, phonetic: str | None, audio_bytes: bytes
    ) -> PronunciationScore:
        _ = (word, phonetic, audio_bytes, self._api_key)
        raise AppError(
            "speech_engine_unavailable",
            "云发音引擎尚未接入完整评测",
            status_code=503,
        )
