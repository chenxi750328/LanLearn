#!/usr/bin/env python3
"""LIVE GPU pronunciation evidence — Fake=0, real faster-whisper.

Run (WSL):
  cd '/mnt/d/work/AI PROGRAME/es'
  . .venv-speech/bin/activate
  pip install -e '.[dev]'  # fastapi etc for full app optional
  PYTHONPATH=src python scripts/live_speech_gpu_evidence.py
"""
from __future__ import annotations

import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
OUT = ROOT / "docs" / "superpowers" / "qa" / "2026-07-28-pronunciation-phoneme-live-evidence.json"


def _espeak_wav(text: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    wav = dest.with_suffix(".tmp.wav")
    subprocess.run(
        ["espeak-ng", "-v", "en-us", "-w", str(wav), text],
        check=True,
    )
    # normalize to 16k mono
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(wav),
            "-ac",
            "1",
            "-ar",
            "16000",
            str(dest),
        ],
        check=True,
    )
    wav.unlink(missing_ok=True)


def main() -> int:
    sys.path.insert(0, str(ROOT / "src"))
    import torch
    from es_app.adapters.local_whisper_align import FasterWhisperAsr, LocalWhisperAlignEngine

    cuda = torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if cuda else None
    print("cuda", cuda, device_name, flush=True)
    if not cuda:
        print("FAIL: no CUDA", flush=True)
        return 2

    good = FIX / "speech_good_cat.wav"
    bad = FIX / "speech_bad_cat.wav"
    _espeak_wav("cat", good)
    _espeak_wav("cut", bad)
    print("wrote", good, bad, flush=True)

    asr = FasterWhisperAsr(model_size="large-v3", device="cuda")
    eng = LocalWhisperAlignEngine(asr, model_name="faster-whisper-large-v3")
    print("health", eng.health_check(), flush=True)

    # cold start
    t0 = time.perf_counter()
    r0 = eng.evaluate("cat", "/kæt/", good.read_bytes())
    cold = time.perf_counter() - t0
    print("cold", cold, "score", r0.score, "hyp", r0.details.hypothesis, flush=True)

    samples = []
    last = None
    for i in range(5):
        t0 = time.perf_counter()
        last = eng.evaluate("cat", "/kæt/", good.read_bytes())
        samples.append(time.perf_counter() - t0)
        print(f"hot[{i}]", samples[-1], "score", last.score, flush=True)

    r_good = eng.evaluate("cat", "/kæt/", good.read_bytes())
    r_bad = eng.evaluate("cat", "/kæt/", bad.read_bytes())
    p50 = statistics.median(samples)
    report = {
        "cuda": True,
        "device": device_name,
        "model": "large-v3",
        "fake": False,
        "cold_sec": cold,
        "hot_samples_sec": samples,
        "p50_sec": p50,
        "p50_pass": p50 <= 12.0,
        "good": {
            "score": r_good.score,
            "hypothesis": r_good.details.hypothesis,
            "feedback": r_good.feedback,
            "engine": r_good.engine,
        },
        "bad": {
            "score": r_bad.score,
            "hypothesis": r_bad.details.hypothesis,
            "feedback": r_bad.feedback,
        },
        "directionality_pass": r_good.score > r_bad.score,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    print("wrote", OUT, flush=True)
    if not report["directionality_pass"]:
        return 3
    if not report["p50_pass"]:
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
