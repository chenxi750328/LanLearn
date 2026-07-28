#!/bin/bash
DIR=/home/cx/.cache/huggingface/hub/models--Systran--faster-whisper-large-v3
for i in 1 2 3 4 5 6; do
  echo "=== $(date +%H:%M:%S) ==="
  du -sh "$DIR" 2>/dev/null || echo "no dir"
  find "$DIR" -name '*.incomplete' -printf '%s %p\n' 2>/dev/null
  pgrep -af 'download_whisper|snapshot_download' | head -3 || true
  sleep 20
done
