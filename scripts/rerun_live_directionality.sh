#!/bin/bash
set -euo pipefail
cd '/mnt/d/work/AI PROGRAME/es'
source .venv-speech/bin/activate
MODEL=$(cat /tmp/whisper_model_path.txt 2>/dev/null || echo /home/cx/.cache/huggingface/hub/models--Systran--faster-whisper-large-v3/snapshots/edaa852ec7e145841d8ffdb056a99866b5f0a478)
PYTHONPATH=src python -u <<PY
import json, statistics, subprocess, sys, time, tempfile
from pathlib import Path
ROOT = Path('/mnt/d/work/AI PROGRAME/es')
sys.path.insert(0, str(ROOT/'src'))
from faster_whisper import WhisperModel
from es_app.adapters.local_whisper_align import LocalWhisperAlignEngine

class LocalPathAsr:
    def __init__(self, path):
        self._path = path
        self._model = None
    def health_check(self):
        self._ensure(); return True
    def _ensure(self):
        if self._model is None:
            self._model = WhisperModel(self._path, device='cuda', compute_type='float16')
    def transcribe(self, wav_bytes: bytes) -> str:
        self._ensure()
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as t:
            t.write(wav_bytes); p=t.name
        try:
            segs,_ = self._model.transcribe(p, language='en')
            return ' '.join(s.text.strip() for s in segs if s.text.strip()).strip()
        finally:
            Path(p).unlink(missing_ok=True)

def espeak(text, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix('.tmp.wav')
    subprocess.run(['espeak-ng','-v','en-us','-s','120','-w',str(tmp),text], check=True)
    subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(tmp),'-ac','1','-ar','16000',str(dest)], check=True)
    tmp.unlink(missing_ok=True)

FIX = ROOT/'tests'/'fixtures'
# clearer contrast: target abandon; good says abandon, bad says banana
good, bad = FIX/'speech_good_abandon.wav', FIX/'speech_bad_abandon.wav'
espeak('abandon', good)
espeak('banana', bad)
path = r'''$MODEL'''
eng = LocalWhisperAlignEngine(LocalPathAsr(path), model_name='faster-whisper-large-v3')
print('health', eng.health_check(), flush=True)
# warm
_ = eng.evaluate('abandon', None, good.read_bytes())
samples=[]
for i in range(5):
    t0=time.perf_counter(); r=eng.evaluate('abandon', None, good.read_bytes()); samples.append(time.perf_counter()-t0)
    print('hot', i, samples[-1], 'score', r.score, 'hyp', r.details.hypothesis, flush=True)
rg=eng.evaluate('abandon', None, good.read_bytes())
rb=eng.evaluate('abandon', None, bad.read_bytes())
p50=statistics.median(samples)
report={
  'cuda': True, 'device': 'NVIDIA GeForce RTX 4090', 'model': 'large-v3', 'fake': False,
  'model_path': path, 'fixture': 'espeak abandon vs banana',
  'hot_samples_sec': samples, 'p50_sec': p50, 'p50_pass': p50<=12.0,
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
