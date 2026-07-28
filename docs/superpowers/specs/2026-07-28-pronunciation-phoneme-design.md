# 发音评测（音素质量）— 设计

**日期：** 2026-07-28  
**状态：** **H-SPEC-1 设计已批准**（2026-07-28 人回「设计批准」；对话 §1–§3 此前已同意）  
**Change 名（建议）：** `pronunciation-phoneme`  
**依据：** `docs/superpowers/specs/2026-07-24-english-learning-design.md` §5.3；人审 H-AC 打回 `qa/2026-07-28-pronunciation-hac-reject.md`  
**取代：** `docs/superpowers/specs/2026-07-27-pronunciation-design.md` 中「启发式 MVP / Q-PERF≤2s / Fake 可当验收」条款（该文件保留作废档说明，不再作为实现依据）

## 0. 背景与纠偏

- **原始需求（2026-07-24 §5.3）：** 录音 → WSL 侧评测 → 分数/纠错；意图为真评测。  
- **偏差：** `3e685e6`（2026-07-27 16:21）实现用 `Audio size bytes=` 文本 prompt；随后 `b6b38b3` / `6b0789b` 将启发式写入计划与设计。  
- **2026-07-28 H-AC：** 不通过（假评测）。本设计按 **B（音素/发音质量）** + **C（本机优先，云可选兜底）** 重开，**质量不降级**。  
- **本机算力：** WSL 可见 **RTX 4090 24GB**；足以跑 Whisper large-v3 + 音素对齐，不得以「没算力」为由降质。

## 1. 目标

1. Web：对词条录音或上传 → 真听音频评测。  
2. **本机 GPU 主路径：** faster-whisper **large-v3**（CUDA）→ 目标音标/音素对齐 → score + 音素级中文纠错。  
3. 写入 `progress_events`（`kind=speech`）。  
4. 引擎不可用/超时 → **503**；背词/模考主路径不受影响。  
5. **云引擎仅可选兜底**（本机不可用时）；不得为刷延迟而默认走糙模型或启发式。  
6. 人验收 **禁止** 默认 `ES_SPEECH_FAKE=1`。

## 2. 范围

| 做 | 不做 |
|----|------|
| `PronunciationPort` + 本机 Whisper 对齐引擎 | 启发式 / `Audio size` 打分路径（删除或永不注册） |
| multipart `POST /speech/evaluate` 契约升级（含 `engine`/`details`） | 用 Ollama 文本模型冒充发音引擎 |
| 可选云引擎（同端口契约） | 完整托福口语套题 |
| UI 第 5 节录音+上传；诚实文案（非「启发式」） | 华为端 UI（另计划） |
| 好读/错读方向性夹具 + 三证门禁 | 为 P50 把默认模型降为 tiny/base |
| Fake **仅** CI/单测 | Fake 作为人验收默认 |

## 3. 质量基线（不可降级）

1. 必须解码并送入 ASR；禁止按音频字节长度或纯元数据猜分。  
2. 默认模型：**faster-whisper large-v3 + CUDA**（或人批的同等/更强档）。  
3. 分数来自 **目标音素序列 vs 假设音素序列的对齐代价**（编辑距离等），不是 LLM 闲聊。  
4. **方向性：** 同一目标词，好读夹具 score **严格高于** 错读夹具。  
5. 云：仅本机不可用时启用；**本机质量档不得因「有云」而降级。**  
6. 旧承诺 **平均 ≤2s** 作废（与 B + large-v3 冲突）。

## 4. 架构

```text
UI 录音/上传 → POST /speech/evaluate
                 → SpeechService（校验、超时、写 progress）
                     → Lexicon（word + phonetic）
                     → PronunciationPort
                          ├─ LocalWhisperAlignEngine（主，GPU）
                          │    decode(ffmpeg) → whisper large-v3
                          │    → IPA/phoneme align → score + feedback
                          └─ CloudPronunciationEngine（可选兜底）
                 ← PronunciationResult
```

| 组件 | 职责 |
|------|------|
| `SpeechService` | 编排；不直连 Whisper/云 HTTP |
| `PronunciationPort` | `evaluate(word, phonetic, audio_bytes) → PronunciationScore` |
| `LocalWhisperAlignEngine` | 本机主实现 |
| `CloudPronunciationEngine` | 可选；无密钥则不注册 |
| `FakePronunciation` | 仅测试 |

**配置（草案）**

| 变量 | 默认 | 说明 |
|------|------|------|
| `SPEECH_ENGINE` | `auto` | `local` \| `auto`（本机→云）\| `cloud` |
| `WHISPER_MODEL` | `large-v3` | 禁止文档/脚本默认改为 tiny/base |
| `SPEECH_TIMEOUT_SEC` | `30` | 单次硬超时 → 503 |
| `ES_SPEECH_FAKE` | 未设置/0 | 仅测试显式开启；`start.ps1` **不得**默认=1 |
| 云密钥 | 无 | 有则注册云引擎 |

**相对旧 `feat/pronunciation`：** 启发式 `OllamaClient.evaluate_pronunciation` 删除或永不挂到评测路径；Ollama 可留作他用。

## 5. API 契约

**请求：** `multipart/form-data` — `word_id` + `audio`

**成功 200：**

```json
{
  "word_id": 1,
  "score": 0.86,
  "feedback": "元音 /æ/ 偏短；尾辅音 /t/ 未送气清楚",
  "model": "faster-whisper-large-v3",
  "engine": "local_whisper_align",
  "details": {
    "hypothesis": "cat",
    "target_phonemes": ["k", "æ", "t"],
    "aligned_errors": [{"op": "sub", "ref": "æ", "hyp": "e"}]
  }
}
```

`score`：0–1。`details` 对人验收与方向性测试可观测；UI 可折叠展示。

| 情况 | HTTP | code |
|------|------|------|
| 无音频 / 坏 word_id | 400 | `invalid_speech_request` |
| 本机不可用且无云 | 503 | `speech_engine_unavailable` |
| 超时 | 503 | `speech_timeout` |

## 6. UI

- 独立「发音评测」区：选词、麦克风录音、上传、提交。  
- 展示 score、feedback；可展示音素错误摘要。  
- 文案不得写「启发式」；可写「本机 Whisper + 音素对齐」。  
- 503：中文 toast；不打断背词/模考。

## 7. 测试与门禁（双轴）

| 轴 | 项 | 过线标准 |
|----|-----|----------|
| F-OR | 真音频出分 + 音素向 feedback | 本机引擎 |
| F-OR | 好读 > 错读 | 同词夹具严格不等式 |
| F-SR | 200/400/503 + engine/details | 契约测 |
| F-AR | Fake 仅单测 | 与人验收隔离 |
| Q-REL | 宕/超时 503；主路径可用 | pytest + Playwright |
| Q-PERF | 本机 GPU **热路径**连续 ≥5 次 **P50 ≤ 12s**（冷启动不计）；超时 30s fail-closed | 计时包在 `SpeechService.evaluate` |
| Q-PERF | 默认模型档位门禁 | 不得默认可降为 tiny/base |

**三证（同回合）：** pytest 全绿 + Playwright 全绿（e2e **不**依赖 Fake 默认；无 GPU 的 CI 可 mark，须另附 WSL GPU 证据）+ 双轴矩阵人审。

**H-AC 最低动作：** Fake 关；GPU+模型就绪；真麦出分且含音素向纠错；错读分数更低；回 `发音验收通过` / `打回：…`。

## 8. 风险

| 风险 | 缓解 |
|------|------|
| 音标缺失/不标准 | 词库 phonetic → IPA 规则表；缺失时明确 400/降级策略写进计划 |
| webm 解码 | ffmpeg 统一转 wav；夹具用固定格式 |
| CI 无 GPU | 单测 Fake + 方向性可用轻量 stub；真引擎证在 WSL GPU job / 人验收 |
| 云与本机分数标度不一 | 响应带 `engine`；矩阵分引擎陈述；人验收以本机为准 |
| 旧枝污染 | 新 change/枝实现；启发式枝不合入或以本设计替换后方可 |

## 9. 成功标准

宣称「音素发音特性完成」前须齐：§7 三证、默认非 Fake、方向性夹具绿、人审 H-AC 通过。  
**禁止：** 仅 pytest、仅 Fake 出分、或再次把启发式写成 MVP。

## 10. 对话批准记录

| 节 | 内容 | 人审 |
|----|------|------|
| §1 | 质量基线（GPU、不降级、作废 ≤2s） | 同意 2026-07-28 |
| §2 | 架构与 API | 同意 2026-07-28 |
| §3 | 测试与验收门禁 | 同意 2026-07-28 |
