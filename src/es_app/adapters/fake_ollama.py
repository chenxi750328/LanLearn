from __future__ import annotations

import time

from es_app.errors import AppError
from es_app.speech.models import PronunciationScore


class FakeOllama:
    def __init__(
        self,
        *,
        healthy: bool = True,
        score: float = 0.85,
        feedback: str = "发音清晰",
        model: str = "fake",
        delay_sec: float = 0.0,
    ):
        self._healthy = healthy
        self._score = score
        self._feedback = feedback
        self._model = model
        self._delay_sec = delay_sec

    def health_check(self) -> bool:
        return self._healthy

    def evaluate_pronunciation(self, word: str, audio_bytes: bytes) -> PronunciationScore:
        if self._delay_sec > 0:
            time.sleep(self._delay_sec)
        if not self._healthy:
            raise AppError(
                "ollama_unavailable",
                "发音评测不可用：Ollama 未就绪",
                status_code=503,
            )
        if not audio_bytes:
            raise AppError(
                "invalid_speech_request",
                "音频为空",
                status_code=400,
            )
        _ = word
        return PronunciationScore(
            score=self._score,
            feedback=self._feedback,
            model=self._model,
        )
