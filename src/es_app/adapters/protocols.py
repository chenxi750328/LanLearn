from __future__ import annotations

from typing import Protocol

from es_app.speech.models import PronunciationScore


class OcrPort(Protocol):
    def extract_text(self, image_bytes: bytes) -> str: ...


class VisionOcrPort(Protocol):
    def enhance_text(self, image_bytes: bytes, base_text: str) -> str: ...


class OllamaPort(Protocol):
    def health_check(self) -> bool: ...


class PronunciationPort(Protocol):
    def health_check(self) -> bool: ...

    def evaluate(
        self, word: str, phonetic: str | None, audio_bytes: bytes
    ) -> PronunciationScore: ...


class NoopVisionOcr:
    def enhance_text(self, image_bytes: bytes, base_text: str) -> str:
        return base_text
