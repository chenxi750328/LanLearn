from __future__ import annotations

from es_app.adapters.protocols import PronunciationPort
from es_app.errors import AppError
from es_app.speech.models import PronunciationScore


class CompositePronunciationEngine:
    def __init__(
        self,
        primary: PronunciationPort,
        fallback: PronunciationPort | None = None,
    ):
        self._primary = primary
        self._fallback = fallback

    def health_check(self) -> bool:
        if self._primary.health_check():
            return True
        if self._fallback is not None and self._fallback.health_check():
            return True
        return False

    def evaluate(
        self, word: str, phonetic: str | None, audio_bytes: bytes
    ) -> PronunciationScore:
        if self._primary.health_check():
            return self._primary.evaluate(word, phonetic, audio_bytes)
        if self._fallback is not None and self._fallback.health_check():
            return self._fallback.evaluate(word, phonetic, audio_bytes)
        raise AppError(
            "speech_engine_unavailable",
            "发音评测引擎不可用",
            status_code=503,
        )
