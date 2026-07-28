from __future__ import annotations

import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from datetime import datetime, timezone

from es_app.adapters.protocols import PronunciationPort
from es_app.errors import AppError
from es_app.lexicon.store import LexiconStore
from es_app.speech.models import PronunciationResult


class SpeechService:
    def __init__(
        self,
        conn: sqlite3.Connection,
        lexicon: LexiconStore,
        engine: PronunciationPort,
        *,
        timeout_sec: float = 30.0,
    ):
        self._conn = conn
        self._lexicon = lexicon
        self._engine = engine
        self._timeout_sec = timeout_sec

    def evaluate(self, *, word_id: int, audio_bytes: bytes) -> PronunciationResult:
        if not audio_bytes:
            raise AppError(
                "invalid_speech_request",
                "请上传音频文件",
                status_code=400,
            )
        try:
            word = self._lexicon.get_by_id(word_id)
        except Exception as exc:  # noqa: BLE001
            raise AppError(
                "invalid_speech_request",
                f"词条不存在: {word_id}",
                status_code=400,
            ) from exc
        if word is None or not getattr(word, "word", None):
            raise AppError(
                "invalid_speech_request",
                f"词条不存在: {word_id}",
                status_code=400,
            )

        if not self._engine.health_check():
            raise AppError(
                "speech_engine_unavailable",
                "发音评测引擎不可用",
                status_code=503,
            )

        try:
            with ThreadPoolExecutor(max_workers=1) as pool:
                fut = pool.submit(
                    self._engine.evaluate,
                    word.word,
                    getattr(word, "phonetic", None),
                    audio_bytes,
                )
                score = fut.result(timeout=self._timeout_sec)
        except FuturesTimeout as exc:
            raise AppError(
                "speech_timeout",
                f"发音评测超时（>{self._timeout_sec}s）",
                status_code=503,
            ) from exc
        except AppError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise AppError(
                "speech_engine_unavailable",
                "发音评测失败",
                status_code=503,
                details=str(exc),
            ) from exc

        now = datetime.now(timezone.utc).isoformat()
        payload = {
            "score": score.score,
            "feedback": score.feedback,
            "model": score.model,
            "engine": score.engine,
        }
        self._conn.execute(
            """
            INSERT INTO progress_events (kind, word_id, payload_json, created_at)
            VALUES ('speech', ?, ?, ?)
            """,
            (word_id, json.dumps(payload, ensure_ascii=False), now),
        )
        self._conn.commit()

        return PronunciationResult(
            word_id=word_id,
            score=score.score,
            feedback=score.feedback,
            model=score.model,
            engine=score.engine,
            details=score.details,
        )
