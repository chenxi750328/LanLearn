# Pronunciation Phoneme (真听音 + 音素对齐) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` **only after** A2 eng-review CLEAR **and** human **H-SPEC-2 计划批准**. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace heuristic/Fake-as-product pronunciation with **local GPU Whisper large-v3 + phoneme alignment** scoring, optional cloud fallback, upgraded API (`engine`/`details`), directionality fixtures, and human acceptance without default Fake.

**Architecture:** Introduce `PronunciationPort` (separate from Ollama). `SpeechService` loads word+phonetic, enforces timeout, calls local `LocalWhisperAlignEngine` (ffmpeg decode → ASR → IPA align → score), optionally falls back to `CloudPronunciationEngine`. Remove `OllamaClient.evaluate_pronunciation` heuristic path. Fake engine **tests only**.

**Tech Stack:** FastAPI, SQLite progress, `faster-whisper` (CUDA), ffmpeg CLI, lightweight IPA/g2p (`eng-to-ipa` or phonetic tokenizer), pytest + Playwright.

**Design (H-SPEC-1 已批):** [`docs/superpowers/specs/2026-07-28-pronunciation-phoneme-design.md`](../specs/2026-07-28-pronunciation-phoneme-design.md)  
**本计划状态：** **A2 ENG CLEARED**（2026-07-28）；★ **停等 H-SPEC-2「计划批准」**（批准前不写业务码、不验收）。

## Process order（含人工卡点 — 代理必须停等）

```text
H-SPEC-1 设计批准 ✓（2026-07-28「设计批准」）
  → A1 写本计划（本文件）
  → A2 plan eng-review → ENG CLEARED
  → ★ H-SPEC-2 人批计划（停等：「计划批准」）
  → 代理起草「发音测试用例」交付件（人读双轴清单，非 pytest 源码）
  → ★ H-TEST 人审测试用例（停等：「发音用例通过」）—— 未过不得当 A9 完成、不得进 H-AC
  → A4–A7 feat 实现（TDD：自动化测必须可映射到已批用例 ID）
  → A8 code review → A9 三证 → A10 → A12
  → ★ H-AC-1 人审完备度（停等：「发音完备度通过」）
  → ★ H-AC-2 人验收（停等：「发音验收通过」；须 Fake=0 + GPU）
  → ★ H-MERGE 人选定合入方式
  → A14 ship/merge
  → ★ H-ARCH 人允归档（停等：「允许归档」）
```

**禁止：** 计划未批就实现；**测试用例未人审就宣称测完/索要验收**；A8–A12 未齐就索要验收；Fake/启发式再次当人验收；为刷 P50 默认降模型档；跳过任一 ★ 人审卡点。

## Human approval gates（人工审批点 — 对齐 MVP §H2）

代理跑 A1–A17 **不能替代**产品负责人签字。下列卡点 **必须停等**真人原话；不得用「代理自批 / 默认通过 / 先合入再补签字」代替。

| 卡点 | 时机 | 人审什么 | 人审材料（上限一页） | 通过原话 | 打回原话 |
|------|------|----------|----------------------|----------|----------|
| **H-SPEC-1** | 设计稿完成后、写大段代码前 | 范围/非目标/质量基线（真听音 B、本机优先 C、不降级） | 设计 md | `设计批准` | `打回：…` |
| **H-SPEC-2** | A1 计划 + OpenSpec 骨架就绪、**任何业务码之前** | 计划是否可测、门禁是否齐、人工卡点是否齐全 | 本计划 + OpenSpec proposal 摘要 | `计划批准` | `打回：…` |
| **H-TEST** | H-SPEC-2 后、A9/H-AC 前（**建议在大批实现/自动化编码前**） | **测试用例是否覆盖设计承诺**（真听音、方向性、503、P50、非 Fake 默认、主路径不回归）；用例 ID 是否可追溯 | `docs/superpowers/qa/pronunciation-phoneme-test-cases.md`（双轴用例表：ID / 轴 / 步骤要点 / 期望；**禁止**甩 pytest/e2e 全文） | `发音用例通过` | `打回：TC-ID` |
| **H-AC-1** | A8–A12 CLEAR 且 H-TEST CLEAR 之后 | **双轴完备度**（F + Q-REL + Q-PERF）；用例执行是否对上已批 TC | `acceptance-pronunciation-phoneme-matrix.md` §0 | `发音完备度通过` | `打回：F-/Q-/G-ID` |
| **H-AC-2** | H-AC-1 通过后 | 本机 GPU 真麦/真音频：出分 + 音素向纠错 + 错读更低分 | `…-hac-summary.md` 一行结论 + 怎么验 30s | `发音验收通过` | `打回：…` |
| **H-MERGE** | H-AC-2 通过后、合入前 | 合入方式：`--no-ff` 本地 / PR / 暂缓 | 一句话选项 | `合入：no-ff` / `合入：PR` / `暂缓合入` | — |
| **H-ARCH** | OpenSpec archive 前 | 是否允许归档 change | archive 清单 | `允许归档` | `暂缓归档` |

**状态（本变更）：**

| 卡点 | 状态 |
|------|------|
| H-SPEC-1 | **CLEAR** — 2026-07-28「设计批准」 |
| H-SPEC-2 | **PENDING** — A2 CLEAR；等「计划批准」 |
| H-TEST | **BLOCKED** — 等 H-SPEC-2；再等人审用例 |
| H-AC-1 / H-AC-2 / H-MERGE / H-ARCH | **BLOCKED** — 未到时机 |

**代理硬停规则：**

1. 未见 `计划批准` → **禁止** Task 0b 之后的业务实现（adapters/speech/UI 行为变更）。  
2. 未见 `发音用例通过` → **禁止**宣称 A9 完成、**禁止**索要 H-AC-1/2；自动化用例若已写，只能标 provisional，不得当验收证据。  
3. A8/A9/A10/A12 任一未 CLEAR → **禁止**索要 H-AC。  
4. 未见 `发音完备度通过` → **禁止**推进 H-AC-2 / 合入话术。  
5. 未见 `发音验收通过` → **禁止** A14 ship / 宣称产品可用。  
6. 未见 `合入：…` → **禁止** merge/push 当完成。  
7. 未见 `允许归档` → **禁止** OpenSpec archive。  
8. 人审材料 **禁止**甩 §D / pytest 全文 / Playwright 日志；H-TEST 只给用例表；H-AC 只给矩阵 §0 + 一行摘要 +（H-AC-2）怎么验步骤。

## Quality gates（代理门禁 + 人工卡点）

| # | 阶段 | 谁 | 判据 |
|---|------|-----|------|
| A1 | 本计划 | 代理 | 本文件 + OpenSpec `pronunciation-phoneme` |
| A2 | plan eng-review | 代理 | 文末 `## GSTACK REVIEW REPORT` + ENG CLEARED |
| **H-SPEC-2** | 人批计划 | **人** | 「计划批准」 |
| **H-TEST** | 人审测试用例 | **人** | 「发音用例通过」（见用例交付件） |
| A4–A7 | feat 实现 + TDD | 代理 | 枝 `feat/pronunciation-phoneme`；测映射已批 TC-ID |
| A8 | 全枝 code review | 代理 | 书面 Verdict |
| A9 | pytest + 起服 + Playwright | 代理 | 同回合证据；**且** H-TEST 已 CLEAR |
| A10 | Playwright + 可选 `/qa` | 代理 | 系统测绿或书面债务 |
| A12 | 最终 diff review | 代理 | CLEAR；若打回则改码重跑 A9/A10 |
| **H-AC-1** | 完备度 | **人** | 「发音完备度通过」 |
| **H-AC-2** | 验收 | **人** | 「发音验收通过」（Fake=0 + GPU） |
| **H-MERGE** | 合入方式 | **人** | 「合入：no-ff\|PR」或「暂缓合入」 |
| A14–A15 | ship / finishing | 代理 | 仅在 H-MERGE 之后 |
| **H-ARCH** | archive | **人** | 「允许归档」 |

## Global Constraints

- 本机优先 GPU：`WHISPER_MODEL` 默认 **`large-v3`**；禁止脚本/文档默认改为 tiny/base。
- 必须听真实音频；禁止 `Audio size` / 元数据猜分。
- `ES_SPEECH_FAKE` 默认关；`scripts/start.ps1` **不得**默认 `ES_SPEECH_FAKE=1`。
- 超时默认 **`SPEECH_TIMEOUT_SEC=30`** → 503 `speech_timeout`；引擎全挂 → 503 `speech_engine_unavailable`。
- Q-PERF：本机 GPU **热路径** ≥5 次 **P50 ≤ 12s**（冷启动不计）。
- 方向性：同词好读 score **严格高于** 错读。
- 领域包不直连 Whisper/云 HTTP 细节以外的泄漏：引擎在 `adapters/`；`SpeechService` 只依赖 `PronunciationPort`。
- 完成门禁：pytest + Playwright + 双轴矩阵；e2e 不依赖 Fake 默认；无 GPU CI 可 mark，须附 WSL GPU 证据。
- 云可选兜底；人验收以本机为准。
- **音标：** 优先词库 `phonetic`（IPA）；缺失则 `eng-to-ipa(word)`；仍空 → 400 `invalid_speech_request`（不得静默 0 分糊弄）。
- **种子词：** TOEFL builtin 词条应带可用 phonetic；实现期核对/补齐高频评测词。
- **旧枝：** 从 `feat/pronunciation` 分出后，启发式代码必须删除或永不挂载，不得残留为默认路径。
- **进度：** 成功评测须写 `kind=speech` 并反映 `speech_attempts`（对应用例 TC-F-07）。

## File map

| Path | Responsibility |
|------|----------------|
| `src/es_app/adapters/protocols.py` | Add `PronunciationPort`; keep `OllamaPort` **without** speech evaluate |
| `src/es_app/adapters/fake_pronunciation.py` | Test-only Fake |
| `src/es_app/adapters/audio_decode.py` | webm/ogg/wav → PCM/wav path via ffmpeg |
| `src/es_app/adapters/phonemes.py` | phonetic/word → phoneme list; align; score; Chinese feedback |
| `src/es_app/adapters/local_whisper_align.py` | Local GPU engine |
| `src/es_app/adapters/cloud_pronunciation.py` | Optional cloud; no-op/unavailable if no key |
| `src/es_app/adapters/ollama_client.py` | **Delete** `evaluate_pronunciation` heuristic |
| `src/es_app/adapters/fake_ollama.py` | Remove speech methods if unused |
| `src/es_app/speech/models.py` | `PronunciationScore` + `PronunciationResult` with `engine`, `details` |
| `src/es_app/speech/service.py` | Wire `PronunciationPort`, new error codes |
| `src/es_app/config.py` | whisper/engine/timeout defaults |
| `src/es_app/main.py` | Build engine chain; Fake only if env |
| `static/index.html`, `static/app.js` | Panel 5; copy「本机 Whisper + 音素对齐」 |
| `scripts/start.ps1` | No Fake default; print GPU/model hints |
| `tests/test_phonemes.py`, `tests/test_speech.py`, `tests/test_speech_perf.py` | Unit/API/perf |
| `tests/fixtures/speech_good_cat.wav`, `speech_bad_cat.wav` | Directionality (generate in Task) |
| `e2e/system.spec.ts` | S-SPEECH without Fake-default assumption |
| `openspec/changes/pronunciation-phoneme/` | New change artifacts |
| `docs/superpowers/qa/pronunciation-phoneme-test-cases.md` | **人审测试用例表**（H-TEST；双轴 + TC-ID） |
| `docs/superpowers/qa/acceptance-pronunciation-phoneme-matrix.md` | Dual-axis |

---

### Task 0a: OpenSpec 骨架（可在 H-SPEC-2 **之前**，仍属文档）

**Files:**
- Create: `openspec/changes/pronunciation-phoneme/proposal.md`, `design.md`（指针到已批 design）, `tasks.md`（勾选镜像本计划；文首写明 ★ 人审卡点）
- Modify: `docs/superpowers/plans/2026-07-24-pronunciation.md`（已指向本计划则核对）

- [ ] **Step 1:** 写 OpenSpec proposal（含 H-SPEC/H-AC/H-MERGE/H-ARCH 停等规则摘要）  
- [ ] **Step 2:** Commit `docs: open pronunciation-phoneme OpenSpec change`  
- [ ] **Step 3:** ★ **停等 H-SPEC-2** — 向人出示：本计划路径 +「请回复：计划批准 / 打回：…」；**未见批准不得进入 Task 0b / Task 0c**

---

### Task 0b: 建枝（**仅 H-SPEC-2 通过后**）

**Files:** Branch `feat/pronunciation-phoneme`

- [ ] **Step 1: 确认人审日志已记「计划批准」日期**（写入本计划「状态」表）  
- [ ] **Step 2: Create branch**

```powershell
git checkout feat/pronunciation
git checkout -b feat/pronunciation-phoneme
```

- [ ] **Step 3:** Commit 空提交或 docs 注记 `chore: start feat/pronunciation-phoneme after H-SPEC-2`

---

### Task 0c: ★ 测试用例交付件 + H-TEST（人工审批点，**A9/H-AC 前置**）

**Files:**
- Create: `docs/superpowers/qa/pronunciation-phoneme-test-cases.md`

**用例表最低列：** `TC-ID` | 轴(F/Q) | 场景 | 前置 | 步骤要点 | 期望 | 自动化映射（可后填 pytest/e2e 名）

**必须覆盖的 TC（可增不可默删）：**

| TC-ID | 要点 |
|-------|------|
| TC-F-01 | 真音频 → 200 + score + 音素向 feedback + `engine=local_whisper_align` |
| TC-F-02 | 同词好读 score **>** 错读 |
| TC-F-03 | 无音频 / 坏 word_id → 400 |
| TC-F-04 | 引擎不可用 → 503 `speech_engine_unavailable`；背词仍可用 |
| TC-F-05 | 超时 → 503 `speech_timeout` |
| TC-F-06 | UI 文案非「启发式」；主路径不回归 |
| TC-Q-REL-01 | Fake 默认关闭；`start.ps1` 不设 Fake=1 |
| TC-Q-PERF-01 | 热路径 P50 ≤ 12s（GPU）；默认模型 large-v3 |
| TC-F-07 | 成功评测后 progress `kind=speech` / `speech_attempts` 增加 |

- [ ] **Step 1:** 代理写齐用例表（人读；禁止附 pytest 源码当主材料）  
- [ ] **Step 2:** Commit `docs: pronunciation-phoneme test cases for H-TEST`  
- [ ] **Step 3:** ★ **停等** — 只发用例表路径 +「请回复：`发音用例通过` / `打回：TC-ID`」  
- [ ] **Step 4:** 人回通过后，更新本计划状态表 H-TEST=CLEAR；打回则改用例再请审  
- [ ] **硬停：** 未见 `发音用例通过` → 不得宣称 A9 完成、不得进入 Task 14 H-AC

---

### Task 1: Models + PronunciationPort + FakePronunciation

**Gate:** 仅在 ★ H-SPEC-2 `计划批准` 之后开始；自动化断言的 TC 映射在 ★ H-TEST 通过后视为验收证据。

**Files:**
- Modify: `src/es_app/speech/models.py`
- Modify: `src/es_app/adapters/protocols.py`
- Create: `src/es_app/adapters/fake_pronunciation.py`
- Create: `tests/test_fake_pronunciation.py`

**Interfaces:**
- Produces:

```python
class AlignError(BaseModel):
    op: str  # sub|ins|del
    ref: str | None = None
    hyp: str | None = None

class PronunciationDetails(BaseModel):
    hypothesis: str
    target_phonemes: list[str]
    aligned_errors: list[AlignError]

class PronunciationScore(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    feedback: str
    model: str
    engine: str
    details: PronunciationDetails

class PronunciationPort(Protocol):
    def health_check(self) -> bool: ...
    def evaluate(
        self, word: str, phonetic: str | None, audio_bytes: bytes
    ) -> PronunciationScore: ...
```

- Consumes: none

- [ ] **Step 1: Write failing test**

```python
# tests/test_fake_pronunciation.py
from es_app.adapters.fake_pronunciation import FakePronunciation
from es_app.errors import AppError
import pytest

def test_fake_pronunciation_scores():
    fake = FakePronunciation(healthy=True, score=0.9, hypothesis="cat")
    r = fake.evaluate("cat", "/kæt/", b"audio")
    assert r.score == 0.9
    assert r.engine == "fake"
    assert r.details.hypothesis == "cat"
    assert r.details.target_phonemes  # non-empty from phonetic or word

def test_fake_pronunciation_unhealthy():
    fake = FakePronunciation(healthy=False)
    with pytest.raises(AppError) as ei:
        fake.evaluate("cat", None, b"x")
    assert ei.value.code == "speech_engine_unavailable"
    assert ei.value.status_code == 503
```

- [ ] **Step 2: Run** `pytest tests/test_fake_pronunciation.py -v` → FAIL (import)

- [ ] **Step 3: Implement models, protocol, FakePronunciation** (Fake may call `phonemes.target_phonemes` once Task 2 exists; until then Fake can hardcode `["k","æ","t"]` for tests that pass phonetic `/kæt/` — prefer implementing Task 2 first in same session if import cycles)

- [ ] **Step 4: pytest PASS → commit** `feat: add PronunciationPort and FakePronunciation`

---

### Task 2: Phoneme tokenize + align + score

**Files:**
- Create: `src/es_app/adapters/phonemes.py`
- Create: `tests/test_phonemes.py`
- Add dep: `eng-to-ipa` in `pyproject.toml` / `requirements.txt`

**Interfaces:**
- Produces:

```python
def target_phonemes(word: str, phonetic: str | None) -> list[str]:
    """Prefer IPA in phonetic; else g2p(word). Raise ValueError if empty."""

def hypothesis_phonemes(hypothesis_text: str) -> list[str]: ...

def align_phonemes(ref: list[str], hyp: list[str]) -> list[AlignError]: ...

def score_from_alignment(ref: list[str], errors: list[AlignError]) -> float:
    """score = max(0, 1 - len(errors)/max(len(ref),1))"""

def feedback_zh(errors: list[AlignError]) -> str:
    """Short Chinese tips from ops; if no errors:『音素对齐良好』"""
```

- [ ] **Step 1: Failing tests**

```python
from es_app.adapters.phonemes import (
    target_phonemes, align_phonemes, score_from_alignment, feedback_zh, hypothesis_phonemes,
)

def test_target_from_ipa_phonetic():
    assert target_phonemes("cat", "/kæt/") == ["k", "æ", "t"]

def test_perfect_align_score_one():
    ref = ["k", "æ", "t"]
    err = align_phonemes(ref, ref)
    assert err == []
    assert score_from_alignment(ref, err) == 1.0

def test_substitution_lowers_score():
    ref = ["k", "æ", "t"]
    err = align_phonemes(ref, ["k", "e", "t"])
    assert any(e.op == "sub" for e in err)
    assert score_from_alignment(ref, err) < 1.0

def test_directionality_same_ref():
    ref = target_phonemes("cat", "/kæt/")
    good = align_phonemes(ref, hypothesis_phonemes("cat"))
    bad = align_phonemes(ref, hypothesis_phonemes("cut"))
    assert score_from_alignment(ref, good) > score_from_alignment(ref, bad)
```

- [ ] **Step 2: RED → implement IPA strip/tokenize (keep æ, ʃ, etc.) + Levenshtein ops → GREEN**

- [ ] **Step 3: Commit** `feat: phoneme tokenize align and score`

---

### Task 3: Audio decode via ffmpeg

**Files:**
- Create: `src/es_app/adapters/audio_decode.py`
- Create: `tests/test_audio_decode.py`
- Fixture: minimal wav bytes in test (no ffmpeg needed for wav passthrough)

**Interfaces:**
- `def to_wav_bytes(audio_bytes: bytes, filename_hint: str = "audio.webm") -> bytes`
- If already RIFF/WAVE, return as-is; else `ffmpeg -i pipe:0 -f wav pipe:1`; missing ffmpeg → `AppError("speech_engine_unavailable", ...)`

- [ ] TDD: wav passthrough; monkeypatch missing ffmpeg → 503 code  
- [ ] Commit `feat: decode upload audio to wav via ffmpeg`

---

### Task 4: LocalWhisperAlignEngine (injectable ASR)

**Files:**
- Create: `src/es_app/adapters/local_whisper_align.py`
- Create: `tests/test_local_whisper_align.py`

**Interfaces:**
- Consumes: `to_wav_bytes`, phoneme helpers
- Produces:

```python
class AsrPort(Protocol):
    def transcribe(self, wav_bytes: bytes) -> str: ...

class StubAsr:
    def __init__(self, text: str): self._text = text
    def transcribe(self, wav_bytes: bytes) -> str:
        assert wav_bytes; return self._text

class FasterWhisperAsr:
    def __init__(self, model_size: str = "large-v3", device: str = "cuda"): ...
    def transcribe(self, wav_bytes: bytes) -> str: ...

class LocalWhisperAlignEngine:
    engine_id = "local_whisper_align"
    def __init__(self, asr: AsrPort, *, model_name: str = "faster-whisper-large-v3"): ...
    def health_check(self) -> bool: ...
    def evaluate(self, word, phonetic, audio_bytes) -> PronunciationScore: ...
```

- [ ] **Step 1: Unit test without GPU** — inject `StubAsr("cat")` vs `StubAsr("cut")` for word `cat` phonetic `/kæt/`; assert good.score > bad.score; `engine == "local_whisper_align"`; `details.aligned_errors` list

- [ ] **Step 2: Implement LocalWhisperAlignEngine.evaluate**

```python
def evaluate(self, word, phonetic, audio_bytes):
    if not audio_bytes:
        raise AppError("invalid_speech_request", "请上传音频文件", status_code=400)
    wav = to_wav_bytes(audio_bytes)
    hyp = self._asr.transcribe(wav).strip()
    if not hyp:
        # empty ASR → low score, explicit feedback
        ref = target_phonemes(word, phonetic)
        return PronunciationScore(
            score=0.0,
            feedback="未识别到有效语音",
            model=self._model_name,
            engine=self.engine_id,
            details=PronunciationDetails(hypothesis="", target_phonemes=ref, aligned_errors=[]),
        )
    ref = target_phonemes(word, phonetic)
    hyp_ph = hypothesis_phonemes(hyp)
    errors = align_phonemes(ref, hyp_ph)
    return PronunciationScore(
        score=score_from_alignment(ref, errors),
        feedback=feedback_zh(errors),
        model=self._model_name,
        engine=self.engine_id,
        details=PronunciationDetails(
            hypothesis=hyp, target_phonemes=ref, aligned_errors=errors
        ),
    )
```

- [ ] **Step 3: Optional `FasterWhisperAsr` real class** — lazy-import `faster_whisper`; `device="cuda"`; `compute_type="float16"`; health_check tries construct/load once

- [ ] **Step 4: Commit** `feat: local whisper align engine with injectable ASR`

---

### Task 5: Cloud stub + Composite engine (auto)

**Files:**
- Create: `src/es_app/adapters/cloud_pronunciation.py`
- Create: `src/es_app/adapters/composite_pronunciation.py`
- Test: `tests/test_composite_pronunciation.py`

**Interfaces:**
- `CloudPronunciationEngine`: if no `SPEECH_AZURE_SPEECH_KEY` (or chosen env), `health_check()→False`; `evaluate` raises `speech_engine_unavailable`
- `CompositePronunciationEngine(primary, fallback=None)`: try primary if healthy; else fallback; else 503

- [ ] TDD: primary unhealthy → fallback used; both unhealthy → 503  
- [ ] Commit `feat: optional cloud stub and auto composite engine`

---

### Task 6: Config + SpeechService + main wiring; strip Ollama heuristic

**Files:**
- Modify: `src/es_app/config.py` — defaults: `speech_timeout_sec=30`, `whisper_model="large-v3"`, `speech_engine="auto"`, `speech_fake=False`; optional azure key fields
- Modify: `src/es_app/speech/service.py` — depend on `PronunciationPort`; pass `word.phonetic`; map errors; persist `engine` in payload; return `engine`+`details`
- Modify: `src/es_app/speech/models.py` — `PronunciationResult` adds `engine: str`, `details: PronunciationDetails`
- Modify: `src/es_app/main.py` — build Fake | Local | Composite; **never** Ollama for speech
- Modify: `src/es_app/adapters/protocols.py` — remove `evaluate_pronunciation` from `OllamaPort`
- Modify: `src/es_app/adapters/ollama_client.py` — delete heuristic method
- Modify: `src/es_app/adapters/fake_ollama.py` — delete speech methods if unused
- Rewrite: `tests/test_speech.py` for new FakePronunciation + codes

**Config gate test:**

```python
def test_default_whisper_model_is_large_v3(monkeypatch):
    monkeypatch.delenv("WHISPER_MODEL", raising=False)
    get_settings.cache_clear()
    assert get_settings().whisper_model == "large-v3"
```

**Service sketch:**

```python
class SpeechService:
    def __init__(self, conn, lexicon, engine: PronunciationPort, *, timeout_sec: float = 30.0):
        ...
    def evaluate(self, *, word_id: int, audio_bytes: bytes) -> PronunciationResult:
        # validate audio + word as today
        if not self._engine.health_check():
            raise AppError("speech_engine_unavailable", "发音评测引擎不可用", status_code=503)
        try:
            with ThreadPoolExecutor(max_workers=1) as pool:
                fut = pool.submit(self._engine.evaluate, word.word, word.phonetic, audio_bytes)
                score = fut.result(timeout=self._timeout_sec)
        except FuturesTimeout as exc:
            raise AppError("speech_timeout", f"发音评测超时（>{self._timeout_sec}s）", status_code=503) from exc
        # write progress including engine; return PronunciationResult(...)
```

- [ ] Update all speech tests; remove mean≤2s test; add timeout still works with delay Fake  
- [ ] Commit `feat: wire SpeechService to PronunciationPort; remove heuristic Ollama speech`

---

### Task 7: Directionality fixtures + API test

**Files:**
- Create: `tests/fixtures/README_speech_fixtures.md` — how to regenerate with TTS or recorded samples
- Create: `tests/fixtures/speech_good_cat.wav`, `tests/fixtures/speech_bad_cat.wav`  
  - **Generation (allowed in plan):** script using local TTS or pre-commit binaries checked in; if TTS unavailable, use **StubAsr path in unit tests** (Task 4) as required gate, and mark `test_speech_directionality_live` with `@pytest.mark.gpu` using real files once recorded on 4090 machine.
- Test: `tests/test_speech_directionality.py`

```python
@pytest.mark.gpu
def test_live_good_beats_bad(client_live_gpu):
    # same word_id for cat; post good then bad wav; assert good_score > bad_score
    ...
```

- [ ] Commit fixtures + tests `test: pronunciation directionality gates`

---

### Task 8: Q-PERF P50 ≤ 12s (GPU) + Fake latency unit

**Files:**
- Create: `tests/test_speech_perf.py`

```python
def test_fake_engine_p50_under_timeout_budget(data_dir, monkeypatch):
    # Fake delay 0; 5 evaluates; statistics.median(samples) < 1.0  (sanity, not GPU SLO)

@pytest.mark.gpu
def test_local_gpu_hot_path_p50_under_12s(...):
    # 1 warm-up call discarded; then 5 timed SpeechService.evaluate; median <= 12.0
```

- [ ] Commit `test: speech P50 gates for fake and gpu`

---

### Task 9: UI copy + start.ps1

**Files:**
- Modify: `static/index.html`, `static/app.js` — panel 5 if not already; show `engine` + phoneme errors; **remove「启发式」**; text「本机 Whisper + 音素对齐」
- Modify: `scripts/start.ps1` — do **not** set `ES_SPEECH_FAKE=1`; print `WHISPER_MODEL` / CUDA hint; optional `SPEECH_TIMEOUT_SEC=30`

- [ ] Manual smoke note in commit body  
- [ ] Commit `feat: UI honest phoneme copy; start.ps1 no Fake default`

---

### Task 10: Playwright

**Files:**
- Modify: `e2e/system.spec.ts`

```ts
test("S-SPEECH: upload yields score with engine field", async ({ page }) => {
  // create plan → speech panel → upload fixture → expect 得分 and not /启发式/
});
test("S-SPEECH-503: mock evaluate 503 keeps study path", ...);
```

- Env for e2e: prefer `ES_SPEECH_FAKE=1` **only inside playwright webServer env** for CI without GPU; document in `package.json` / plan that **human H-AC must use Fake=0**. Separate optional `S-SPEECH-GPU` project skipped in CI.

- [ ] `npm run test:e2e` green  
- [ ] Commit `test: playwright speech without heuristic copy`

---

### Task 11: Dependencies

**Files:**
- Modify: `pyproject.toml` optional extra `speech = ["faster-whisper>=1.0", "eng-to-ipa>=0.0.2"]` (pin versions available at implement time)
- Modify: `requirements.txt` accordingly
- Doc install: `pip install -e ".[speech,dev]"` + ffmpeg in WSL

- [ ] Commit `build: add speech optional deps for whisper align`

---

### Task 12: 双轴矩阵模板（实现中可写；**填绿须在 A9 后**）

**Files:**
- Create: `docs/superpowers/qa/acceptance-pronunciation-phoneme-matrix.md`（§0 给人看；含 F/Q 行；标明 Fake 非默认、方向性、P50）
- Create: `docs/superpowers/qa/2026-07-28-pronunciation-phoneme-how-to-accept.md`（Fake=0、GPU、30s 步骤）
- Create: `docs/superpowers/qa/2026-07-28-pronunciation-phoneme-hac-summary.md`（A9 后填）
- Supersede note on old `acceptance-pronunciation-matrix.md`

- [ ] Commit `docs: phoneme dual-axis acceptance matrix templates`

---

### Task 13: A8 → A9 → A10 → A12（代理；完成后才能问人）

- [ ] **前置确认：** H-TEST 已 CLEAR（`发音用例通过`）  
- [ ] A8 书面 Verdict（CRITICAL 必须清）  
- [ ] A9 pytest + Playwright 同回合证据归档；报告中列出 **TC-ID → 自动化** 映射  
- [ ] A10 Playwright CLEAR（`/qa` 可记可选债务）  
- [ ] A12 最终 diff CLEAR；若否 → 改码 → 重跑相关 A9/A10 → 再 A12  
- [ ] **禁止**在本 Task 完成前发送「请验收通过」；**禁止**在 H-TEST 未过时把 A9 标完成

---

### Task 14: ★ H-AC-1 完备度（人工审批点）

- [ ] **前置：** H-TEST + A8–A12 CLEAR  
- [ ] 代理更新矩阵 §0 代理结论（PASS/GAP 列表；引用已批 TC-ID）  
- [ ] 代理只发矩阵 §0 + 一句「请回复：发音完备度通过 / 打回：F-/Q-/G-ID」  
- [ ] ★ **停等** 人回 `发音完备度通过`  
- [ ] 若打回：按 ID 改 → 重跑相关测 → 再请 H-AC-1（不得跳到 H-AC-2）

---

### Task 15: ★ H-AC-2 验收（人工审批点）

- [ ] 确认 `ES_SPEECH_FAKE` 未开；GPU + large-v3 就绪  
- [ ] 代理发：`how-to-accept` + hac-summary 一行结论  
- [ ] ★ **停等** 人回 `发音验收通过`（须其本机真听音体验，非 Fake）  
- [ ] 若打回：记 `qa/…-hac-reject.md` → 回实现 → 重跑 A9/A12 → 再 H-AC-1/2

---

### Task 16: ★ H-MERGE + A14 + ★ H-ARCH（人工审批点）

- [ ] ★ **停等** 人回 `合入：no-ff` / `合入：PR` / `暂缓合入`  
- [ ] 仅在明确合入指令后执行 merge/PR（A14）  
- [ ] ★ **停等** 人回 `允许归档` 后再 OpenSpec archive（H-ARCH）  
- [ ] 更新本计划「状态」表全部 CLEAR

---

## Spec coverage self-check

| Spec § | Task |
|--------|------|
| §1 真听音 GPU large-v3 | T4, T6, T11 |
| §2 PronunciationPort / 禁启发式 | T1, T6 |
| §3 质量/方向性 | T2, T4, T7 |
| §4 架构 composite/cloud | T5 |
| §5 API engine/details | T1, T6 |
| §6 UI | T9 |
| §7 门禁 P50/三证 | T8, T10, T12–13 |
| §8 风险 phonetic/ffmpeg | T2, T3 |
| §9 成功标准 / 人审 | T14–T16（H-AC-1/2、H-MERGE、H-ARCH） |
| 人工审批点专章 | Human approval gates（含 **H-TEST**）+ Quality gates + T0a/T0c/T14–16 |
| Fake 非默认 | T6, T9 |
| 旧 ≤2s 作废 | T6, T8 |

## Placeholder scan

No TBD. Cloud is stub-capable (health false without key) — full Azure payload mapping is optional enhancement inside Task 5 if key present; without key, composite still satisfies C.

## Type consistency

- Port method name: **`evaluate(word, phonetic, audio_bytes)`** everywhere (not `evaluate_pronunciation`).
- Error codes: `speech_engine_unavailable`, `speech_timeout`, `invalid_speech_request`.
- `engine` string: `local_whisper_align` | `fake` | `cloud_azure` (if implemented).

---

## GSTACK REVIEW REPORT

| Review | Status | Notes |
|--------|--------|-------|
| Eng Review | **CLEAR**（run 1，2026-07-28） | 见下；计划已按决议改稿 |
| Human H-SPEC-2 | **PENDING** | 请批「计划批准」 |
| Human H-TEST | **BLOCKED** | 等 H-SPEC-2 后出用例表 |

### Findings → resolutions

| # | Issue | Severity | Resolution |
|---|-------|----------|------------|
| 1 | OpenSpec `pronunciation-phoneme` 缺失，H-SPEC-2 材料不齐 | High | 已建 `openspec/changes/pronunciation-phoneme/`；旧 `pronunciation` 标 SUPERSEDED |
| 2 | 音标缺失策略未写入 Global Constraints | Medium | 已写：phonetic → eng-to-ipa → 400；种子补 phonetic |
| 3 | H-TEST 必含 TC 缺 progress/`speech_attempts` | Medium | 已加 **TC-F-07** |
| 4 | Task 1 未标明须等 H-SPEC-2 | Medium | Task 1 增加 Gate |
| 5 | 从启发式枝分叉可能残留 Ollama 发音路径 | High | Global Constraints：必须删除/永不挂载；Task 6 负责 |
| 6 | `eng-to-ipa` 非音位学金标准 | Accepted risk | 优先词库 IPA；人验收以本机对齐可分为准；不对齐质量降为启发式 |
| 7 | CI Fake vs 人验收 Fake=0 易混 | Medium | 已写：e2e 仅 webServer 可 Fake；H-AC 强制 Fake=0 |
| 8 | 人工卡点曾缺「测试用例人审」 | Critical（流程） | 已加 **H-TEST** + Task 0c（本 run 前已合入） |

### Architecture / tests / perf

- **Architecture:** `PronunciationPort` 与 Ollama 解耦正确；composite 本机→云符合 C；4090 + large-v3 与质量基线一致。  
- **Tests:** 人读 TC（H-TEST）→ 自动化映射 → 三证；方向性与 P50 有任务。  
- **Perf:** 旧 ≤2s 已废；P50≤12s + timeout 30s 可测。  
- **Human gates:** H-SPEC / H-TEST / H-AC / H-MERGE / H-ARCH 齐全且有停等原话。

**VERDICT:** **ENG CLEARED** — 下一步 ★ 人回 **`计划批准`**（或 `打回：…`）。批准前禁止业务实现与 H-TEST/H-AC 索要。  
**NO UNRESOLVED DECISIONS**（#6 为已接受风险，已写入约束）。
