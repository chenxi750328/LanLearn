from __future__ import annotations

import time

from es_app.adapters.phonemes import target_phonemes
from es_app.errors import AppError
from es_app.speech.models import PronunciationDetails, PronunciationScore


class FakePronunciation:
    def __init__(
        self,
        *,
        healthy: bool = True,
        score: float = 0.85,
        feedback: str = "发音清晰",
        model: str = "fake",
        hypothesis: str = "ok",
        delay_sec: float = 0.0,
    ):
        self._healthy = healthy
        self._score = score
        self._feedback = feedback
        self._model = model
        self._hypothesis = hypothesis
        self._delay_sec = delay_sec

    def health_check(self) -> bool:
        return self._healthy

    def evaluate(
        self, word: str, phonetic: str | None, audio_bytes: bytes
    ) -> PronunciationScore:
        if self._delay_sec > 0:
            time.sleep(self._delay_sec)
        if not self._healthy:
            raise AppError(
                "speech_engine_unavailable",
                "发音评测引擎不可用",
                status_code=503,
            )
        if not audio_bytes:
            raise AppError(
                "invalid_speech_request",
                "音频为空",
                status_code=400,
            )
        try:
            ph = target_phonemes(word, phonetic)
        except ValueError as exc:
            raise AppError(
                "invalid_speech_request",
                f"无法得到音素：{word}",
                status_code=400,
                details=str(exc),
            ) from exc
        return PronunciationScore(
            score=self._score,
            feedback=self._feedback,
            model=self._model,
            engine="fake",
            details=PronunciationDetails(
                hypothesis=self._hypothesis,
                target_phonemes=ph,
                aligned_errors=[],
            ),
        )
