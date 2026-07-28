# 发音评测（pronunciation）— 设计

**日期：** 2026-07-27  
**状态：** **已作废（实现依据）** — 2026-07-28 H-AC 打回（启发式假评测）。后续以实现为准：`docs/superpowers/specs/2026-07-28-pronunciation-phoneme-design.md`  
**依据（历史）：** `docs/superpowers/specs/2026-07-24-english-learning-design.md` §5.3 / §5.5 / §6；入口计划 `plans/2026-07-24-pronunciation.md`  
**修订：** 2026-07-27 — 曾承诺 Q-PERF≤2s 与「启发式 MVP」（已被音素设计取代，勿再实现）

## 1. 目标

把当前 `POST /speech/evaluate` **503 stub** 升级为可用闭环：

1. Web UI 对某词发起录音（或上传音频）  
2. 后端经 `OllamaPort` 调用 **已有 WSL Ollama** 评测  
3. 返回分数 + 简短纠错文案  
4. 写入 `progress_events`  
5. Ollama 不可用时仍返回 **503 + ErrorBody**，背词/模考主路径不受影响  
6. **性能：** 评测请求服务端处理 **平均 ≤ 2 秒**（见 §6 Q-PERF）

## 2. 范围

| 做 | 不做 |
|----|------|
| `OllamaPort` 扩展评测方法 + 真实/ Fake 适配器 | 再装 Windows Ollama |
| `POST /speech/evaluate` 收 multipart 音频 + `word_id` | 完整托福口语套题 |
| 进度事件 `kind=speech` | 华为端录音 UI（归华为计划） |
| Web：词条旁「测发音」最小控件 | Vision OCR 增强 |
| Fake + Playwright + 性能门禁 | 云 ASR / 第三方付费引擎 |
| 超时/慢请求 fail-closed | 无上限排队、无限等待模型 |

## 3. API 契约（相对现状）

**请求：** `multipart/form-data`

| 字段 | 说明 |
|------|------|
| `word_id` | 词库 ID |
| `audio` | 音频文件（MVP：Chromium MediaRecorder webm） |

**成功 200：**

```json
{
  "word_id": 1,
  "score": 0.0,
  "feedback": "…",
  "model": "…"
}
```

`score`：0–1 浮点（UI 可显示百分制）。

**失败：**

| 情况 | 码 | code |
|------|-----|------|
| 无音频 / 坏 word_id | 400 | `invalid_speech_request` |
| Ollama 宕/未配置 | 503 | `ollama_unavailable` |
| **超过时限（默认 2s）** | 503 | `ollama_unavailable` 或 `speech_timeout`（实现选定一码，矩阵写死） |

可选响应头：`Retry-After`。

## 4. 架构

```text
UI 录音/夹具 → POST /speech/evaluate
                 → SpeechService（计时 + 超时预算）
                     → LexiconStore.get(word_id)
                     → OllamaPort.evaluate_pronunciation(word, audio_bytes)
                     → progress_events(kind=speech)
                 ← PronunciationResult
```

- 具体客户端：`adapters/ollama_client.py`；测用 `FakeOllama`。  
- 配置：`OLLAMA_HOST`、`OLLAMA_SPEECH_MODEL`、**`SPEECH_TIMEOUT_SEC=2`**（平均 SLO 的硬上限；单次调用不得超过此时限）。
- **MVP 诚实说明：** 首版 Ollama 路径可为「启发式」（prompt + 音频元数据）；真·听音频多模态另开变更，不假装已 ASR。

## 5. UI

- 「测发音」：录音或选文件 → 上传 → 展示 score/feedback。  
- 超时/503：toast 中文，不打断背词/模考。  

## 6. 测试（双轴）

| 轴 | 项 | 承诺？ |
|----|-----|--------|
| F-OR | 上传/录音→出分；无 Ollama→503 且主路径可用 | 是 |
| F-SR | 200/400/503 契约 | 是 |
| F-AR | Fake 打分与超时映射 | 是 |
| Q-REL | 宕机/超时 fail-closed | 是 |
| **Q-PERF** | **服务端 evaluate 平均耗时 ≤ 2.0s**（同环境连续 ≥5 次；Fake 路径自动化必测；真 Ollama 有实例时 live 同口径，无实例则环境 BLOCK 并保留超时门禁） | **是（本修订承诺）** |
| Q-SEC / Q-SCA / Q-OBS… | 未单列 | BLOCK |

**Q-PERF 量法：** 在 `SpeechService.evaluate`（或 TestClient 打 `/speech/evaluate`）外包计时，去掉浏览器录音时间；断言 `mean(samples) <= 2.0`。单次硬超时 = `SPEECH_TIMEOUT_SEC`（默认 2）。

## 7. 成功标准（与托福 MVP 同级 — **禁止只写 pytest**）

宣称「发音特性可用 / 完成」前，**同一回合**须齐：

1. **L1/L2：** `pytest` 全绿（含 speech 功能、503、**平均 ≤2s 性能用例**）。  
2. **L3：** `npm run test:e2e` / Playwright 全绿（含发音上传出分或受控 503；**且**计划→背词→模考主路径不回归）。  
3. **完备度：** 双轴验收矩阵（F + Q-REL + **Q-PERF**）代理填完，人审通过或按 GAP 关闭。  
4. **降级：** Ollama 关闭时主路径 e2e 仍绿；speech 为 503 而非挂死。  
5. OpenSpec change `pronunciation` 可归档门禁（§J 同类：三证 + 人审）。  

**明确禁止：** 仅用 pytest 绿、或仅 HTTP 探活、或跳过 Playwright 宣称「网页上能测发音」。

## 8. 风险

| 风险 | 缓解 |
|------|------|
| 模型输出非结构化 | Prompt 约束 JSON；解析失败 → 503 |
| 浏览器音频格式不一 | MVP 只保证 Chromium webm；e2e 用夹具文件 |
| 真机 Ollama 经常 >2s | 单次超时 2s → 503；调小 prompt/模型；平均 SLO 在 Fake 自动化锁死，live 有机再验 |
| 成功标准写残 | §7 强制 pytest **+** Playwright **+** 矩阵，与 MVP 纪律一致 |
