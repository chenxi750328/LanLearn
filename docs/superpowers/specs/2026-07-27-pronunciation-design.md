# 发音评测（pronunciation）— 设计

**日期：** 2026-07-27  
**状态：** 待批准（H-SPEC）  
**依据：** `docs/superpowers/specs/2026-07-24-english-learning-design.md` §5.3 / §5.5 / §6；入口计划 `plans/2026-07-24-pronunciation.md`

## 1. 目标

把当前 `POST /speech/evaluate` **503 stub** 升级为可用闭环：

1. Web UI 对某词发起录音（或上传音频）  
2. 后端经 `OllamaPort` 调用 **已有 WSL Ollama** 评测  
3. 返回分数 + 简短纠错文案  
4. 写入 `progress_events`  
5. Ollama 不可用时仍返回 **503 + ErrorBody**，背词/模考主路径不受影响  

## 2. 范围

| 做 | 不做 |
|----|------|
| `OllamaPort` 扩展评测方法 + 真实/ Fake 适配器 | 再装 Windows Ollama |
| `POST /speech/evaluate` 收 multipart 音频或 base64 + `word_id` | 完整托福口语套题 |
| 进度事件 `kind=speech` | 华为端录音 UI（归华为计划） |
| Web：词条旁「测发音」最小控件 | Vision OCR 增强 |
| FakeOllama 单测 + 可选 live 冒烟（有 Ollama 时） | 云 ASR / 第三方付费引擎 |

## 3. API 契约（相对现状）

**请求（建议）：** `multipart/form-data`

| 字段 | 说明 |
|------|------|
| `word_id` | 词库 ID |
| `audio` | 音频文件（webm/wav/ogg，MVP 接受常见浏览器录音格式） |

**成功 200：**

```json
{
  "word_id": 1,
  "score": 0.0,
  "feedback": "…",
  "model": "…"
}
```

`score`：0–1 浮点（UI 可显示为百分制）。

**失败：**

| 情况 | 码 | code |
|------|-----|------|
| 无音频 / 坏 word_id | 400 | `invalid_speech_request` |
| Ollama 宕/超时/未配置模型 | 503 | `ollama_unavailable`（可带 `Retry-After`） |

## 4. 架构

```text
UI 录音 → POST /speech/evaluate
            → SpeechService
                → LexiconStore.get(word_id)
                → OllamaPort.evaluate_pronunciation(word, audio_bytes)
                → progress_events(kind=speech)
            ← SpeechResult
```

- 领域仍不直连 HTTP 客户端实现细节；具体客户端放 `adapters/ollama_client.py`。  
- `FakeOllama`：单测返回固定分数；`health_check` 可关。  
- 配置：继续 `OLLAMA_HOST`；新增可选 `OLLAMA_SPEECH_MODEL`（默认一本地常用 tag，如 `llama3.2` 或文档写明需用户已拉取的模型名）。

## 5. UI

- 背词区或计划信息旁：对当前词「测发音」→ 浏览器 `MediaRecorder` → 上传。  
- 展示 score + feedback；503 时 toast 中文错误，不打断背词。  

## 6. 测试（双轴）

| 轴 | 项 |
|----|-----|
| F-OR | 录音→出分；无 Ollama→503 主路径仍可用 |
| F-SR | evaluate 200/400/503 契约 |
| F-AR | FakeOllama 解析/打分映射 |
| Q-REL | Ollama 宕 fail-closed 503 |
| Q-PERF/SEC/… | 本特性未承诺 → BLOCK |

## 7. 成功标准

1. Fake 路径下 pytest 全绿，含 speech 200 与 503。  
2. 有 Ollama 时可选手动/live：真实录音或夹具音频拿到非 stub 响应。  
3. 关闭 Ollama 时背词/模考 e2e 仍绿；speech 仍 503。  
4. OpenSpec change `pronunciation` 提案 + 实现后可 archive。  

## 8. 风险

| 风险 | 缓解 |
|------|------|
| 模型输出非结构化 | Prompt 约束 JSON；解析失败 → 503 或 502+明确 code |
| 浏览器音频格式不一 | MVP 只保证 Chromium MediaRecorder webm；其它 400 |
| 无 GPU 很慢 | 超时 → 503；不做性能门禁（Q-PERF BLOCK） |
