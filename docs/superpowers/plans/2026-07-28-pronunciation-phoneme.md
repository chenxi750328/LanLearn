# Pronunciation Phoneme (真听音 + 音素对齐) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` **only after** A2 eng-review CLEAR **and** human **H-SPEC-2 计划批准**. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace heuristic/Fake-as-product pronunciation with **local GPU Whisper large-v3 + phoneme alignment** scoring, optional cloud fallback, upgraded API (`engine`/`details`), directionality fixtures, and human acceptance without default Fake.

**Architecture:** Introduce `PronunciationPort` (separate from Ollama). `SpeechService` loads word+phonetic, enforces timeout, calls local `LocalWhisperAlignEngine` (ffmpeg decode → ASR → IPA align → score), optionally falls back to `CloudPronunciationEngine`. Remove `OllamaClient.evaluate_pronunciation` heuristic path. Fake engine **tests only**.

**Tech Stack:** FastAPI, SQLite progress, `faster-whisper` (CUDA), ffmpeg CLI, lightweight IPA/g2p (`eng-to-ipa` or phonetic tokenizer), pytest + Playwright.

**Design (H-SPEC-1 已批):** [`docs/superpowers/specs/2026-07-28-pronunciation-phoneme-design.md`](../specs/2026-07-28-pronunciation-phoneme-design.md)  
**本计划状态：** 待 A2 eng-review + **H-SPEC-2「计划批准」**（批准前不写业务码、不验收）。

## Process order

```text
H-SPEC-1 设计批准 ✓
  → A1 写本计划（本文件）
  → A2 plan eng-review → ENG CLEARED
  → H-SPEC-2 计划批准
  → A4 feat/pronunciation-phoneme 实现（TDD）→ A8/A9/A10/A12
  → H-AC → A14
```

**禁止：** 计划未批就实现；Fake/启发式再次当人验收；为刷 P50 默认降模型档。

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
| `docs/superpowers/qa/acceptance-pronunciation-phoneme-matrix.md` | Dual-axis |

---

### Task 0: Branch + OpenSpec + design pointer

**Files:**
- Branch: `feat/pronunciation-phoneme` from current `feat/pronunciation` (keeps speech UI work) **or** from `master` if cleaner; prefer `feat/pronunciation` tip then replace engine.
- Create: `openspec/changes/pronunciation-phoneme/proposal.md`, `design.md` (pointer to spec), `tasks.md`
- Modify: `docs/superpowers/plans/2026-07-24-pronunciation.md` → point to this plan
- Modify: `docs/superpowers/specs/2026-07-28-pronunciation-phoneme-design.md` status already H-SPEC-1

- [ ] **Step 1: Create branch**

```powershell
git checkout feat/pronunciation
git checkout -b feat/pronunciation-phoneme
```

- [ ] **Step 2: Scaffold OpenSpec change** (proposal: why heuristic rejected; design link; tasks checklist mirroring this plan)

- [ ] **Step 3: Commit**

```powershell
git add openspec/changes/pronunciation-phoneme docs/superpowers/plans/2026-07-24-pronunciation.md
git commit -m "docs: open pronunciation-phoneme change and plan pointer"
```

---

### Task 1: Models + PronunciationPort + FakePronunciation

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

### Task 12: QA matrix + H-AC stub (no ask for验收 until A8–A12)

**Files:**
- Create: `docs/superpowers/qa/acceptance-pronunciation-phoneme-matrix.md`
- Create: `docs/superpowers/qa/2026-07-28-pronunciation-phoneme-hac-summary.md` (template; fill after A9)
- Supersede note on old `acceptance-pronunciation-matrix.md`

- [ ] Commit `docs: phoneme dual-axis acceptance matrix`

---

### Task 13: A8–A12 evidence (after implementation)

- [ ] A8 code review written verdict  
- [ ] A9 pytest + Playwright evidence  
- [ ] A10/A12 CLEAR  
- [ ] **Then** ask human H-AC with Fake=0 + GPU steps  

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
| Fake 非默认 | T6, T9 |
| 旧 ≤2s 作废 | T6, T8 |

## Placeholder scan

No TBD. Cloud is stub-capable (health false without key) — full Azure payload mapping is optional enhancement inside Task 5 if key present; without key, composite still satisfies C.

## Type consistency

- Port method name: **`evaluate(word, phonetic, audio_bytes)`** everywhere (not `evaluate_pronunciation`).
- Error codes: `speech_engine_unavailable`, `speech_timeout`, `invalid_speech_request`.
- `engine` string: `local_whisper_align` | `fake` | `cloud_azure` (if implemented).
