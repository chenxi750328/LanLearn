from es_app.adapters.local_whisper_align import LocalWhisperAlignEngine, StubAsr


def _wav() -> bytes:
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


def test_stub_asr_directionality():
    wav = _wav()
    good = LocalWhisperAlignEngine(StubAsr("cat")).evaluate("cat", "/kæt/", wav)
    bad = LocalWhisperAlignEngine(StubAsr("cut")).evaluate("cat", "/kæt/", wav)
    assert good.engine == "local_whisper_align"
    assert good.score > bad.score
    assert good.details.target_phonemes
