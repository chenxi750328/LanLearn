## MODIFIED Requirements

### Requirement: Speech evaluation
系统 SHALL 接受 `POST /speech/evaluate`（multipart：`word_id` + `audio`），经 Ollama 适配器返回 0–1 分数与反馈，并写入 `progress_events`（kind=`speech`）。  
Ollama 不可用或超过 `SPEECH_TIMEOUT_SEC`（默认 2 秒）时 SHALL 返回 503 且业务 code 为 `ollama_unavailable` 或 `speech_timeout`，且不得影响背词/模考主路径。  
服务端 Fake/自动化路径下，连续 ≥5 次评测的平均耗时 SHALL ≤ 2.0 秒。

#### Scenario: Evaluate with audio succeeds
- **WHEN** 词库存在该 `word_id` 且适配器健康，客户端上传音频
- **THEN** HTTP 200，body 含 `score`（0–1）、`feedback`、`word_id`，并新增一条 speech progress 事件

#### Scenario: Unavailable or timeout
- **WHEN** 适配器不健康或单次调用超过时限
- **THEN** HTTP 503，ErrorBody 含 `code`/`message`/`details`

#### Scenario: Invalid request
- **WHEN** 缺少 audio 或 word_id 无效
- **THEN** HTTP 400，code 表示 `invalid_speech_request`
