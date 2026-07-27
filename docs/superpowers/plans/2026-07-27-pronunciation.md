# Pronunciation Evaluation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` **only after** A2 eng-review CLEAR **and** human **H-SPEC-2 计划批准**. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace `POST /speech/evaluate` 503 stub with Ollama-backed pronunciation scoring (Fake for tests), persist `progress_events` kind=`speech`, and add minimal Web upload UI—without breaking the TOEFL main path when Ollama is down; enforce mean server latency ≤ 2s (Fake automated).

**Architecture:** Extend `OllamaPort` with `evaluate_pronunciation(word, audio_bytes) -> PronunciationScore`. `SpeechService` loads the word, enforces `SPEECH_TIMEOUT_SEC`, calls the port, writes progress, returns `PronunciationResult` (adds `word_id`). Real HTTP client in `adapters/ollama_client.py`; tests inject `FakeOllama`. UI: fixture/file upload primary (e2e-stable); optional mic later.

**Tech Stack:** FastAPI, SQLite `progress_events`, stdlib `urllib` (or httpx) for Ollama, static Web UI, pytest + Playwright.

**Design (H-SPEC-1 已批):** `docs/superpowers/specs/2026-07-27-pronunciation-design.md`  
**本计划状态：** A2 ENG CLEARED；**H-SPEC-2 计划批准 2026-07-27**。下步 A8→A14（禁止跳步验收）。

## Process order（纠正）

```text
H-SPEC-1 设计批准
  → A1 写本计划（本文件）
  → A2 /plan-eng-review → ENG CLEARED
  → H-SPEC-2 计划/OpenSpec 批准
  → A4 feat 枝实现（TDD）→ A8/A9/A10/A12
  → H-AC 完备度/验收
  → A14 合入 → H-ARCH 归档
```

**禁止：** 设计一批完就写码；实现完就直接要人「验收通过」。

### Retrospective（流程债）

2026-07-27 曾在 **未完成 A2 / H-SPEC-2** 时于 `feat/pronunciation` 落地实现。  
**处理：** 本文件补齐并完成 eng-review；人批计划后，**不推倒重来**，对已有枝补跑 A8→A14；计划与代码不一致处以**计划为准**回改代码。

## Global Constraints

- Only connect existing WSL Ollama via `OLLAMA_HOST`; never install a second Windows Ollama.
- Domain packages must not import concrete HTTP clients (Adapter discipline).
- On Ollama failure **or timeout**: HTTP 503 + ErrorBody; study/exam must keep working.
- Error body always includes `code`, `message`, `details`.
- Chromium webm + file upload is the supported MVP audio path (mic optional, not e2e-critical).
- **Q-PERF committed:** server-side `/speech/evaluate` **mean latency ≤ 2.0s** over ≥5 Fake samples. `SPEECH_TIMEOUT_SEC` default **2**; overrun → 503 `speech_timeout`.
- **Completion gate:** `pytest` **and** `npm run test:e2e` **and** dual-axis matrix. **Forbidden:** pytest-only「完成」.
- MVP Ollama path may score from prompt + audio **size** metadata if model cannot ingest raw audio bytes; document in UI as「启发式评测」 until multimodal upgrade（见 Review 决议）.

## Quality gates（本特性必做，对齐 MVP §A）

| # | 阶段 | 判据 |
|---|------|------|
| A1 | 本计划 | 本文件 + OpenSpec `openspec/changes/pronunciation/` |
| A2 | `/plan-eng-review` | 文末 `## GSTACK REVIEW REPORT` + ENG CLEARED |
| H-SPEC-2 | 人批计划 | 「计划批准」 |
| A4–A7 | feat 实现+TDD+任务审 | `feat/pronunciation` |
| A8 | 全枝 code review | 书面 Verdict |
| A9 | pytest + 起服 + Playwright | 同回合证据 |
| A10 | Playwright + `/qa` | 报告可复跑 |
| A12 | `/review` 最终 diff | 测完再审 |
| H-AC-1/2 | 双轴矩阵 + 摘要 | 人「完备度/验收通过」 |
| A14–A15 | ship / finishing | 合入选项由人选定 |
| H-ARCH | archive | 「允许归档」 |

---

### Task 0: OpenSpec change + branch（A4 起点，须在 H-SPEC-2 之后）

**Files:**
- Create: `openspec/changes/pronunciation/proposal.md`, `tasks.md`, `specs/learning/spec.md`（**MODIFIED** Speech evaluation）
- Branch: `feat/pronunciation` from `master`

- [ ] **Step 1–3:** 建枝、写 OpenSpec、单独 commit（若枝已存在则核对 delta 与设计一致）

---

### Task 1: Extend OllamaPort + FakeOllama

**Files:**
- Modify: `src/es_app/adapters/protocols.py`
- Create: `src/es_app/adapters/fake_ollama.py`
- Create: `src/es_app/speech/models.py` — `PronunciationScore`（adapter）+ `PronunciationResult`（API）
- Test: `tests/test_speech.py`（或 `test_fake_ollama_speech.py`）

**Interfaces:**
- `OllamaPort.evaluate_pronunciation(...) -> PronunciationScore`
- `FakeOllama(healthy=True, score=0.85, delay_sec=0.0)`

- [ ] TDD RED→GREEN→commit

---

### Task 2: SpeechService + router

**Files:** `speech/service.py`, `speech/router.py`, `main.py`  
**Test:** multipart 200 / 400 / 503 + progress `kind=speech`

- [ ] TDD → commit

---

### Task 2b: Q-PERF ≤2s + timeout

**Files:** `config.py` `SPEECH_TIMEOUT_SEC`; service timeout; `tests/test_speech.py` mean≤2s + delay→`speech_timeout`

- [ ] TDD → commit

---

### Task 3: OllamaClient

**Files:** `adapters/ollama_client.py`; parse JSON unit tests（无 live）

- [ ] TDD → commit  
- [ ] 文档注明：MVP 启发式（音频字节长度进 prompt）；真多模态另开变更

---

### Task 4: `speech_attempts` on progress summary

- [ ] TDD → commit

---

### Task 5: Web UI file upload + Playwright

**Primary:** `#speech-audio-file` + fixture `tests/fixtures/speech_sample.webm`  
**Optional:** MediaRecorder（非 e2e 硬依赖）  
**Env:** Playwright `ES_SPEECH_FAKE=1`

- [ ] e2e `S-SPEECH` + 主路径不回归 → commit

---

### Task 6: Dual-axis matrix + A9 evidence pack

- [ ] `docs/superpowers/qa/acceptance-pronunciation-matrix.md`（含 Q-PERF）
- [ ] 同回合：`pytest -q` **且** `npm run test:e2e`，输出写入 `docs/superpowers/qa/`
- [ ] **禁止**只贴 pytest

---

### Task 7: A8 → A10 → A12 → H-AC → A14

- [ ] A8 requesting-code-review 书面结论  
- [ ] A10 `/qa` Standard（或书面说明与 Playwright 并行证据）  
- [ ] A12 `/review` on final diff  
- [ ] 人审 H-AC（矩阵+一行摘要）  
- [ ] 人选定 merge/PR 后 A14/A15  

---

## Spec coverage self-check

| Design § | Task |
|----------|------|
| API multipart + scores | T2 |
| Fake + OllamaPort | T1 |
| 503 / timeout | T2 / T2b |
| Q-PERF mean≤2s | T2b |
| progress speech | T2 / T4 |
| Web + e2e | T5 |
| pytest+e2e+matrix | T6 |
| No pytest-only | Global + T6–T7 |
| No second Windows Ollama | Global + T3 |

## Out of scope（显式）

- 华为录音 UI、Vision OCR、完整托福口语套题  
- Windows 再装 Ollama  
- 云 ASR / 第三方付费引擎  
- 真多模态「听音频」模型接入（本版启发式；另开变更）  
- **不**把 Q-PERF 标成非目标（已承诺平均 ≤2s）

---

## GSTACK REVIEW REPORT

| Review | Status | Notes |
|--------|--------|-------|
| Eng Review | **CLEAR**（run 1，2026-07-27） | 见下；计划已按决议改稿 |
| Human H-SPEC-2 | **CLEAR** | 用户 2026-07-27：「计划批准」 |

### Findings → resolutions

| # | Issue | Severity | Resolution |
|---|-------|----------|------------|
| 1 | 设计批准后未审计划即实现 | Critical（流程） | 补本审；H-SPEC-2 前不进入 H-AC/合入；已有代码作 provisional |
| 2 | Out of scope 误写「performance SLO」与 Q-PERF 承诺矛盾 | High | 已删除；Q-PERF 保留为承诺 |
| 3 | Port 返回类型计划写 Result、实现/设计为 Score | Medium | 计划统一为 `PronunciationScore` / API `PronunciationResult` |
| 4 | Task5 以 MediaRecorder 为主，e2e 不稳 | Medium | 改为夹具上传为主，mic 可选 |
| 5 | 缺 A8/A10/A12/H-AC 顺序 | High | 已加 Quality gates + Task 7 |
| 6 | Ollama 未真正吞音频字节 | Medium（产品诚实） | MVP 标启发式；多模态另开；UI/设计可补一句 |
| 7 | 真 Ollama 常难稳定 ≤2s | Accepted risk | Fake 锁平均 SLO；单次硬超时 2s→503；live 有机再测 |

### Architecture / tests / perf

- **Architecture:** Adapter 边界清楚；超时放 SpeechService 合理。  
- **Tests:** 计划含 200/400/503/timeout/mean≤2s/e2e；与设计双轴一致。  
- **Perf:** Q-PERF 已承诺；门禁可测。

**VERDICT:** ENG CLEARED + **H-SPEC-2 CLEARED** — proceed A8→A9→A10→A12→H-AC（仍禁止跳步验收）。  
**NO UNRESOLVED DECISIONS**（#6 启发式已写入 Global Constraints）。
