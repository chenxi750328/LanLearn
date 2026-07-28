from es_app.adapters.audio_decode import to_wav_bytes
from es_app.errors import AppError
import pytest


def _minimal_wav() -> bytes:
    # 44-byte header + tiny silent payload (not playable but RIFF/WAVE)
    return (
        b"RIFF"
        + (36).to_bytes(4, "little")
        + b"WAVEfmt "
        + (16).to_bytes(4, "little")
        + (1).to_bytes(2, "little")
        + (1).to_bytes(2, "little")
        + (16000).to_bytes(4, "little")
        + (32000).to_bytes(4, "little")
        + (2).to_bytes(2, "little")
        + (16).to_bytes(2, "little")
        + b"data"
        + (0).to_bytes(4, "little")
    )


def test_wav_passthrough():
    wav = _minimal_wav()
    assert to_wav_bytes(wav) == wav


def test_empty_audio_400():
    with pytest.raises(AppError) as ei:
        to_wav_bytes(b"")
    assert ei.value.code == "invalid_speech_request"
