from es_app.adapters.cloud_pronunciation import CloudPronunciationEngine
from es_app.adapters.composite_pronunciation import CompositePronunciationEngine
from es_app.adapters.fake_pronunciation import FakePronunciation
from es_app.errors import AppError
import pytest


def test_composite_uses_fallback():
    primary = FakePronunciation(healthy=False)
    fallback = FakePronunciation(healthy=True, score=0.7, hypothesis="x")
    eng = CompositePronunciationEngine(primary, fallback)
    assert eng.health_check() is True
    r = eng.evaluate("cat", "/kæt/", b"abc")
    assert r.score == 0.7


def test_composite_both_unhealthy():
    eng = CompositePronunciationEngine(
        FakePronunciation(healthy=False),
        CloudPronunciationEngine(api_key=None),
    )
    assert eng.health_check() is False
    with pytest.raises(AppError) as ei:
        eng.evaluate("cat", None, b"x")
    assert ei.value.code == "speech_engine_unavailable"
