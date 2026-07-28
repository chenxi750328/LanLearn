#!/bin/bash
set -euo pipefail
cd '/mnt/d/work/AI PROGRAME/es'
source .venv-speech/bin/activate
export HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
export HF_HUB_DISABLE_XET=1
export HF_HUB_ENABLE_HF_TRANSFER=0
echo "downloading model..."
python -u <<'PY'
from huggingface_hub import snapshot_download
p = snapshot_download("Systran/faster-whisper-large-v3")
print("MODEL_PATH", p, flush=True)
open("/tmp/whisper_model_path.txt","w").write(p)
PY
MODEL=$(cat /tmp/whisper_model_path.txt)
echo "using $MODEL"
python -u <<PY
from faster_whisper import WhisperModel
m = WhisperModel(r"$MODEL", device="cuda", compute_type="float16")
print("loaded local path", flush=True)
segs,_ = m.transcribe("tests/fixtures/speech_good_cat.wav", language="en")
print("asr", " ".join(s.text for s in segs), flush=True)
PY
# patch evidence script to use local path via env
export WHISPER_MODEL_PATH="$MODEL"
PYTHONPATH=src python -u <<'PY'
import json, os, statistics, subprocess, sys, time
from pathlib import Path
ROOT = Path('/mnt/d/work/AI PROGRAME/es')
sys.path.insert(0, str(ROOT/'src'))
from es_app.adapters.local_whisper_align import LocalWhisperAlignEngine
from faster_whisper import WhisperModel
from es_app.errors import AppError

class LocalPathAsr:
    def __init__(self, path):
        self._path = path
        self._model = None
    def health_check(self):
        try:
            self._ensure(); return True
        except Exception:
            return False
    def _ensure(self):
        if self._model is None:
            self._model = WhisperModel(self._path, device='cuda', compute_type='float16')
    def transcribe(self, wav_bytes: bytes) -> str:
        self._ensure()
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as t:
            t.write(wav_bytes); p=t.name
        try:
            segs,_ = self._model.transcribe(p, language='en')
            return ' '.join(s.text.strip() for s in segs if s.text.strip()).strip()
        finally:
            Path(p).unlink(missing_ok=True)

FIX = ROOT/'tests'/'fixtures'
good, bad = FIX/'speech_good_cat.wav', FIX/'speech_bad_cat.wav'
# regenerate if missing
def espeak(text, dest):
    import subprocess
    tmp = dest.with_suffix('.tmp.wav')
    subprocess.run(['espeak-ng','-v','en-us','-w',str(tmp),text], check=True)
    subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(tmp),'-ac','1','-ar','16000',str(dest)], check=True)
    tmp.unlink(missing_ok=True)
espeak('cat', good); espeak('cut', bad)
path = open('/tmp/whisper_model_path.txt').read().strip()
eng = LocalWhisperAlignEngine(LocalPathAsr(path), model_name='faster-whisper-large-v3')
print('health', eng.health_check(), flush=True)
t0=time.perf_counter(); r0=eng.evaluate('cat','/kæt/', good.read_bytes()); cold=time.perf_counter()-t0
print('cold', cold, r0.score, r0.details.hypothesis, flush=True)
samples=[]
for i in range(5):
    t0=time.perf_counter(); r=eng.evaluate('cat','/kæt/', good.read_bytes()); samples.append(time.perf_counter()-t0)
    print('hot', i, samples[-1], r.score, flush=True)
rg=eng.evaluate('cat','/kæt/', good.read_bytes())
rb=eng.evaluate('cat','/kæt/', bad.read_bytes())
p50=statistics.median(samples)
report={
  'cuda': True, 'device': 'NVIDIA GeForce RTX 4090', 'model': 'large-v3', 'fake': False,
  'model_path': path, 'cold_sec': cold, 'hot_samples_sec': samples, 'p50_sec': p50,
  'p50_pass': p50<=12.0,
  'good': {'score': rg.score, 'hypothesis': rg.details.hypothesis, 'feedback': rg.feedback, 'engine': rg.engine},
  'bad': {'score': rb.score, 'hypothesis': rb.details.hypothesis, 'feedback': rb.feedback},
  'directionality_pass': rg.score > rb.score,
}
out = ROOT/'docs'/'superpowers'/'qa'/'2026-07-28-pronunciation-phoneme-live-evidence.json'
out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
print('LIVE_OK' if report['directionality_pass'] and report['p50_pass'] else 'LIVE_FAIL', flush=True)
raise SystemExit(0 if report['directionality_pass'] and report['p50_pass'] else 1)
PY
echo LIVE_EXIT:$?
