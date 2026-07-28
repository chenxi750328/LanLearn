from __future__ import annotations


class FakeOllama:
    def __init__(self, *, healthy: bool = True):
        self._healthy = healthy

    def health_check(self) -> bool:
        return self._healthy
