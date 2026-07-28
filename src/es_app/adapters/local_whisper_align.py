from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Protocol

from es_app.adapters.audio_decode import to_wav_bytes
from es_app.adapters.phonemes import (
    align_phonemes,
    feedback_zh,
    hypothesis_phonemes,
    score_from_alignment,
    target_phonemes,
)
from es_app.errors import AppError
from es_app.speech.models import PronunciationDetails, PronunciationScore


class AsrPort(Protocol):
    def transcribe(self, wav_bytes: bytes) -> str: ...


class StubAsr:
    def __init__(self, text: str):
        self._text = text

    def transcribe(self, wav_bytes: bytes) -> str:
        if not wav_bytes:
            return ""
        return self._text


class FasterWhisperAsr:
    def __init__(self, model_size: str = "large-v3", device: str = "cuda"):
        self._model_size = model_size
        self._device = device
        self._model = None

    def _ensure(self):
        if self._model is not None:
            return
        try:
            from faster_whisper import WhisperModel  # type: ignore
        except ImportError as exc:
            raise AppError(
                "speech_engine_unavailable",
                "发音评测不可用：未安装 faster-whisper",
                status_code=503,
                details=str(exc),
            ) from exc
        try:
            self._model = WhisperModel(
                self._model_size,
                device=self._device,
                compute_type="float16" if self._device == "cuda" else "int8",
            )
        except Exception as exc:  # noqa: BLE001
            raise AppError(
                "speech_engine_unavailable",
                "发音评测不可用：无法加载 Whisper 模型",
                status_code=503,
                details=str(exc),
            ) from exc

    def health_check(self) -> bool:
        try:
            self._ensure()
            return self._model is not None
        except AppError:
            return False

    def transcribe(self, wav_bytes: bytes) -> str:
        self._ensure()
        assert self._model is not None
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(wav_bytes)
            path = tmp.name
        try:
            segments, _info = self._model.transcribe(path, language="en")
            parts = [seg.text.strip() for seg in segments if seg.text.strip()]
            return " ".join(parts).strip()
        finally:
            Path(path).unlink(missing_ok=True)


class LocalWhisperAlignEngine:
    engine_id = "local_whisper_align"

    def __init__(
        self,
        asr: AsrPort,
        *,
        model_name: str = "faster-whisper-large-v3",
        healthy: bool = True,
    ):
        self._asr = asr
        self._model_name = model_name
        self._healthy = healthy

    def health_check(self) -> bool:
        if not self._healthy:
            return False
        check = getattr(self._asr, "health_check", None)
        if callable(check):
            return bool(check())
        return True

    def evaluate(
        self, word: str, phonetic: str | None, audio_bytes: bytes
    ) -> PronunciationScore:
        if not audio_bytes:
            raise AppError(
                "invalid_speech_request",
                "请上传音频文件",
                status_code=400,
            )
        try:
            ref = target_phonemes(word, phonetic)
        except ValueError as exc:
            raise AppError(
                "invalid_speech_request",
                f"无法得到目标音素：{word}",
                status_code=400,
                details=str(exc),
            ) from exc

        wav = to_wav_bytes(audio_bytes)
        hyp = (self._asr.transcribe(wav) or "").strip()
        if not hyp:
            return PronunciationScore(
                score=0.0,
                feedback="未识别到有效语音",
                model=self._model_name,
                engine=self.engine_id,
                details=PronunciationDetails(
                    hypothesis="",
                    target_phonemes=ref,
                    aligned_errors=[],
                ),
            )
        try:
            hyp_ph = hypothesis_phonemes(hyp)
        except ValueError as exc:
            raise AppError(
                "speech_engine_unavailable",
                f"无法将转写结果转为音素：{hyp!r}",
                status_code=503,
                details=str(exc),
            ) from exc
        errors = align_phonemes(ref, hyp_ph)
        return PronunciationScore(
            score=score_from_alignment(ref, errors),
            feedback=feedback_zh(errors),
            model=self._model_name,
            engine=self.engine_id,
            details=PronunciationDetails(
                hypothesis=hyp,
                target_phonemes=ref,
                aligned_errors=errors,
            ),
        )
