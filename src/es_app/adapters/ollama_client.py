from __future__ import annotations

import urllib.request


class OllamaClient:
    """Ollama adapter for non-speech features (health only for speech removal)."""

    def __init__(self, host: str, *, timeout_sec: float = 2.0):
        self._host = host.rstrip("/")
        self._timeout_sec = timeout_sec

    def health_check(self) -> bool:
        try:
            req = urllib.request.Request(f"{self._host}/api/tags", method="GET")
            with urllib.request.urlopen(req, timeout=min(1.0, self._timeout_sec)) as resp:
                return 200 <= resp.status < 300
        except Exception:  # noqa: BLE001
            return False
