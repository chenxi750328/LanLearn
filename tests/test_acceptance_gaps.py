"""Schema / HTTP negative paths / error contract (G-WORD-VALID, G-HTTP-EMPTY, G-SVC-CONTRACT)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from es_app.config import get_settings
from es_app.main import create_app
from es_app.schemas.word import WordCandidate, compute_incomplete


def test_word_candidate_requires_word_field():
    with pytest.raises(ValidationError) as exc_info:
        WordCandidate.model_validate({"definitions": ["x"]})
    assert "word" in str(exc_info.value)


def test_empty_word_string_rejected_from_complete_pool():
    """空拼写不得当作词条（Schema 拒绝）。"""
    with pytest.raises(ValidationError):
        WordCandidate(word="")
    assert compute_incomplete([]) is True
    assert compute_incomplete(["  "]) is True
    assert compute_incomplete(["勤奋的"]) is False


def test_empty_lexicon_create_plan_http_400(data_dir, monkeypatch):
    monkeypatch.setenv("ES_DATA_DIR", str(data_dir))
    get_settings.cache_clear()
    with TestClient(create_app()) as client:
        conn = client.app.state.conn
        conn.execute("DELETE FROM words")
        conn.commit()

        resp = client.post("/plans", json={"exam_type": "toefl", "daily_quota": 5})
        assert resp.status_code == 400
        body = resp.json()
        assert body["code"] == "empty_lexicon"
        assert isinstance(body["message"], str) and body["message"]
        assert "details" in body


def test_error_body_contract_on_speech_503(data_dir, monkeypatch):
    monkeypatch.setenv("ES_DATA_DIR", str(data_dir))
    monkeypatch.setenv("ES_SPEECH_FAKE", "1")
    get_settings.cache_clear()
    from es_app.adapters.fake_pronunciation import FakePronunciation
    from es_app.lexicon.store import LexiconStore
    from es_app.speech.router import get_speech_service
    from es_app.speech.service import SpeechService

    with TestClient(create_app()) as client:
        app = client.app

        def override():
            return SpeechService(
                app.state.conn,
                LexiconStore(app.state.conn),
                FakePronunciation(healthy=False),
                timeout_sec=2.0,
            )

        app.dependency_overrides[get_speech_service] = override
        words = client.get("/lexicon/words").json()
        resp = client.post(
            "/speech/evaluate",
            data={"word_id": str(words[0]["id"])},
            files={"audio": ("t.webm", b"abc", "audio/webm")},
        )
        assert resp.status_code == 503
        body = resp.json()
        assert set(body.keys()) >= {"code", "message", "details"}
        assert body["code"] == "speech_engine_unavailable"
        assert isinstance(body["message"], str) and body["message"]
