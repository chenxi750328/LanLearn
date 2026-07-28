# 发音音素 — 怎么人工验收（Fake=0）

## 前置

1. 枝：`feat/pronunciation-phoneme`  
2. WSL：RTX GPU、`ffmpeg`、`pip install -e ".[speech,dev]"`（含 faster-whisper）  
3. **不要**设 `ES_SPEECH_FAKE=1`（`start.ps1` 已不默认 Fake）  
4. 可选：`$env:WHISPER_MODEL='large-v3'`；`$env:SPEECH_TIMEOUT_SEC='30'`

```powershell
.\scripts\start.ps1
```

打开 http://127.0.0.1:8000/ui/ → 创建计划 → **5. 发音评测** → 录音或上传 → 应见得分 + `local_whisper_align` + 音素信息。

错读同一词 → 分数应更低。

回：`发音完备度通过`（H-AC-1）后再 `发音验收通过`（H-AC-2）。
