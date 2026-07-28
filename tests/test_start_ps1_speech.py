from pathlib import Path


def test_start_ps1_does_not_default_fake():
    text = Path("scripts/start.ps1").read_text(encoding="utf-8")
    assert "ES_SPEECH_FAKE = \"1\"" not in text
    assert "ES_SPEECH_FAKE='1'" not in text
    assert "WHISPER_MODEL" in text
