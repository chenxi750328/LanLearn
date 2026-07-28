#!/bin/bash
set -euo pipefail
cd '/mnt/d/work/AI PROGRAME/es'
source .venv-speech/bin/activate
pip install -q numpy 'faster-whisper>=1.0' eng-to-ipa
python - <<'PY'
import torch
import faster_whisper
print("cuda", torch.cuda.is_available(), torch.cuda.get_device_name(0))
print("fw", faster_whisper.__version__)
PY
# also need app deps for live script imports (minimal)
pip install -q pydantic pydantic-settings
PYTHONPATH=src python scripts/live_speech_gpu_evidence.py
echo LIVE_EXIT:$?
