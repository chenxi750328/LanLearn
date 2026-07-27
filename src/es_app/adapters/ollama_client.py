from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

from es_app.errors import AppError
from es_app.speech.models import PronunciationScore

_JSON_RE = re.compile(r"\{[^{}]*\}", re.DOTALL)


class OllamaClient:
    def __init__(self, host: str, model: str, *, timeout_sec: float = 2.0):
        self._host = host.rstrip("/")
        self._model = model
        self._timeout_sec = timeout_sec

    def health_check(self) -> bool:
        try:
            req = urllib.request.Request(f"{self._host}/api/tags", method="GET")
            with urllib.request.urlopen(req, timeout=min(1.0, self._timeout_sec)) as resp:
                return 200 <= resp.status < 300
        except Exception:  # noqa: BLE001
            return False

    def evaluate_pronunciation(self, word: str, audio_bytes: bytes) -> PronunciationScore:
        if not self.health_check():
            raise AppError(
                "ollama_unavailable",
                "发音评测不可用：Ollama 未就绪",
                status_code=503,
            )
        prompt = (
            f"You score English pronunciation for the word '{word}'. "
            f"Audio size bytes={len(audio_bytes)}. "
            'Reply with ONLY JSON: {"score": <0..1 float>, "feedback": "<short Chinese tip>"}'
        )
        body = json.dumps(
            {"model": self._model, "prompt": prompt, "stream": False},
            ensure_ascii=False,
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{self._host}/api/generate",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self._timeout_sec) as resp:
                raw = resp.read().decode("utf-8")
        except Exception as exc:  # noqa: BLE001
            raise AppError(
                "ollama_unavailable",
                "发音评测失败：无法调用 Ollama",
                status_code=503,
                details=str(exc),
            ) from exc
        return self._parse_generate_response(raw)

    def _parse_generate_response(self, raw: str) -> PronunciationScore:
        try:
            outer = json.loads(raw)
            text = outer.get("response") or raw
        except json.JSONDecodeError:
            text = raw
        match = _JSON_RE.search(text)
        if not match:
            raise AppError(
                "ollama_unavailable",
                "发音评测失败：模型未返回 JSON",
                status_code=503,
            )
        try:
            data = json.loads(match.group(0))
            score = float(data["score"])
            feedback = str(data.get("feedback") or "已评分")
        except (KeyError, TypeError, ValueError) as exc:
            raise AppError(
                "ollama_unavailable",
                "发音评测失败：无法解析分数",
                status_code=503,
            ) from exc
        score = max(0.0, min(1.0, score))
        return PronunciationScore(score=score, feedback=feedback, model=self._model)
