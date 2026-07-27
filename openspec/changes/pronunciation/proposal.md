# pronunciation

## Why
将 `POST /speech/evaluate` 从 503 stub 升级为可评测闭环：上传音频 → Ollama（或 Fake）打分 → 写入 progress；不可用/超时 fail-closed，不影响背词/模考。

## What Changes
- 扩展 `OllamaPort.evaluate_pronunciation` + FakeOllama / OllamaClient
- `SpeechService` + multipart API；`SPEECH_TIMEOUT_SEC` 默认 2s；平均 ≤2s 门禁
- progress `kind=speech`；summary `speech_attempts`
- Web UI 夹具/录音上传；Playwright 覆盖
- 修改 learning 规格：替换 Speech stub 为真实评测 + 降级

## Non-Goals
- Windows 再装 Ollama、华为录音 UI、完整托福口语套题、Vision OCR
