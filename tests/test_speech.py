from __future__ import annotations

import io
import statistics
import time

import pytest
from fastapi.testclient import TestClient

from es_app.adapters.fake_ollama import FakeOllama
from es_app.config import get_settings
from es_app.errors import AppError
from es_app.main import create_app
from es_app.speech.service import SpeechService


def test_fake_ollama_scores_when_healthy():
    fake = FakeOllama(healthy=True, score=0.9)
    assert fake.health_check() is True
    r = fake.evaluate_pronunciation("abandon", b"fake-audio")
    assert r.score == 0.9
    assert r.feedback
    assert 0.0 <= r.score <= 1.0


def test_fake_ollama_raises_when_unhealthy():
    fake = FakeOllama(healthy=False)
    assert fake.health_check() is False
    with pytest.raises(AppError) as ei:
        fake.evaluate_pronunciation("abandon", b"x")
    assert ei.value.status_code == 503
    assert ei.value.code == "ollama_unavailable"


def _client_fake(data_dir, monkeypatch, *, healthy=True, delay=0.0, timeout=2.0):
    monkeypatch.setenv("ES_DATA_DIR", str(data_dir))
    monkeypatch.setenv("ES_SPEECH_FAKE", "1")
    monkeypatch.setenv("SPEECH_TIMEOUT_SEC", str(timeout))
    get_settings.cache_clear()
    app = create_app()
    # replace ollama inside speech service
    from es_app.speech.router import get_speech_service

    store = None
    conn = None

    def override():
        nonlocal store, conn
        from es_app.lexicon.store import LexiconStore

        conn = app.state.conn
        store = LexiconStore(conn)
        return SpeechService(
            conn,
            store,
            FakeOllama(healthy=healthy, delay_sec=delay),
            timeout_sec=timeout,
        )

    app.dependency_overrides[get_speech_service] = override
    return TestClient(app)


def test_speech_evaluate_200_with_fake(data_dir, monkeypatch):
    with _client_fake(data_dir, monkeypatch) as client:
        words = client.get("/lexicon/words").json()
        wid = words[0]["id"]
        resp = client.post(
            "/speech/evaluate",
            data={"word_id": str(wid)},
            files={"audio": ("t.webm", io.BytesIO(b"\x00\x01fake"), "audio/webm")},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["word_id"] == wid
        assert 0 <= body["score"] <= 1
        assert body["feedback"]
        n = client.app.state.conn.execute(
            "SELECT COUNT(*) AS n FROM progress_events WHERE kind='speech'"
        ).fetchone()["n"]
        assert n >= 1


def test_speech_evaluate_503_when_unhealthy(data_dir, monkeypatch):
    with _client_fake(data_dir, monkeypatch, healthy=False) as client:
        words = client.get("/lexicon/words").json()
        wid = words[0]["id"]
        resp = client.post(
            "/speech/evaluate",
            data={"word_id": str(wid)},
            files={"audio": ("t.webm", io.BytesIO(b"abc"), "audio/webm")},
        )
        assert resp.status_code == 503
        body = resp.json()
        assert body["code"] == "ollama_unavailable"
        assert "message" in body and "details" in body


def test_speech_evaluate_400_without_audio(data_dir, monkeypatch):
    monkeypatch.setenv("ES_DATA_DIR", str(data_dir))
    monkeypatch.setenv("ES_SPEECH_FAKE", "1")
    get_settings.cache_clear()
    with TestClient(create_app()) as client:
        words = client.get("/lexicon/words").json()
        wid = words[0]["id"]
        resp = client.post(
            "/speech/evaluate",
            data={"word_id": str(wid)},
            files={"audio": ("t.webm", io.BytesIO(b""), "audio/webm")},
        )
        assert resp.status_code == 400
        assert resp.json()["code"] == "invalid_speech_request"


def test_speech_evaluate_mean_latency_under_2s(data_dir, monkeypatch):
    with _client_fake(data_dir, monkeypatch) as client:
        words = client.get("/lexicon/words").json()
        wid = words[0]["id"]
        samples = []
        for _ in range(5):
            t0 = time.perf_counter()
            resp = client.post(
                "/speech/evaluate",
                data={"word_id": str(wid)},
                files={"audio": ("t.webm", io.BytesIO(b"abc"), "audio/webm")},
            )
            assert resp.status_code == 200
            samples.append(time.perf_counter() - t0)
        assert statistics.mean(samples) <= 2.0


def test_speech_evaluate_timeout(data_dir, monkeypatch):
    with _client_fake(data_dir, monkeypatch, delay=3.0, timeout=0.5) as client:
        words = client.get("/lexicon/words").json()
        wid = words[0]["id"]
        resp = client.post(
            "/speech/evaluate",
            data={"word_id": str(wid)},
            files={"audio": ("t.webm", io.BytesIO(b"abc"), "audio/webm")},
        )
        assert resp.status_code == 503
        assert resp.json()["code"] == "speech_timeout"


def test_speech_evaluate_400_bad_word_id(data_dir, monkeypatch):
    with _client_fake(data_dir, monkeypatch) as client:
        resp = client.post(
            "/speech/evaluate",
            data={"word_id": "999999"},
            files={"audio": ("t.webm", io.BytesIO(b"abc"), "audio/webm")},
        )
        assert resp.status_code == 400
        assert resp.json()["code"] == "invalid_speech_request"


def test_speech_attempts_in_progress_summary(data_dir, monkeypatch):
    with _client_fake(data_dir, monkeypatch) as client:
        words = client.get("/lexicon/words").json()
        wid = words[0]["id"]
        before = client.get("/progress/summary").json()["speech_attempts"]
        resp = client.post(
            "/speech/evaluate",
            data={"word_id": str(wid)},
            files={"audio": ("t.webm", io.BytesIO(b"abc"), "audio/webm")},
        )
        assert resp.status_code == 200
        after = client.get("/progress/summary").json()["speech_attempts"]
        assert after == before + 1


def test_ollama_client_parse_json():
    import json

    from es_app.adapters.ollama_client import OllamaClient

    client = OllamaClient("http://127.0.0.1:9", "m", timeout_sec=1)
    raw = json.dumps({"response": 'here {"score": 0.7, "feedback": "不错"} ok'})
    score = client._parse_generate_response(raw)
    assert score.score == 0.7
    assert "不错" in score.feedback
