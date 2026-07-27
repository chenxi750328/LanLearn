# Pronunciation Evaluation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace `POST /speech/evaluate` 503 stub with Ollama-backed pronunciation scoring (Fake for tests), persist `progress_events` kind=`speech`, and add minimal Web record→upload UI—without breaking the TOEFL main path when Ollama is down.

**Architecture:** Extend `OllamaPort` with `evaluate_pronunciation(word, audio_bytes) -> PronunciationResult`. `SpeechService` loads the word, calls the port, writes progress, returns score/feedback. Real HTTP client lives in `adapters/ollama_client.py`; tests inject `FakeOllama`. UI uses `MediaRecorder` (Chromium) → multipart upload.

**Tech Stack:** FastAPI, existing SQLite `progress_events`, httpx (or stdlib urllib) for Ollama, static Web UI, pytest + Playwright.

**Design:** `docs/superpowers/specs/2026-07-27-pronunciation-design.md`（须 H-SPEC 批准后再编码）

## Global Constraints

- Only connect existing WSL Ollama via `OLLAMA_HOST`; never install a second Windows Ollama.
- Domain packages must not import concrete HTTP/OCR clients (Adapter discipline).
- On Ollama failure **or timeout**: HTTP 503 + ErrorBody; study/exam must keep working.
- Error body always includes `code`, `message`, `details`.
- Chromium MediaRecorder webm is the supported MVP audio format.
- **Q-PERF committed:** server-side `/speech/evaluate` **mean latency ≤ 2.0s** over ≥5 samples (Fake path automated). `SPEECH_TIMEOUT_SEC` default **2**; single call exceeding budget → 503.
- **Completion gate = MVP-grade:** `pytest` **and** `npm run test:e2e` **and** dual-axis acceptance matrix. **Forbidden:** claim done on pytest-only.

---

### Task 0: OpenSpec change + branch

**Files:**
- Create: `openspec/changes/pronunciation/proposal.md`, `tasks.md`, `specs/learning/spec.md` (delta)
- Branch: `feat/pronunciation` from `master`

- [ ] **Step 1: Create branch**

```bash
git checkout master
git checkout -b feat/pronunciation
```

- [ ] **Step 2: Add OpenSpec change** (minimal ADDED requirement + scenarios: success Fake path; 503 when unhealthy; progress event written)

- [ ] **Step 3: Commit**

```bash
git add openspec/changes/pronunciation
git commit -m "docs: propose OpenSpec change for pronunciation evaluation"
```

---

### Task 1: Extend OllamaPort + FakeOllama

**Files:**
- Modify: `src/es_app/adapters/protocols.py`
- Create: `src/es_app/adapters/fake_ollama.py`
- Create: `src/es_app/speech/models.py` (Pydantic `PronunciationResult`)
- Test: `tests/test_fake_ollama_speech.py`

**Interfaces:**
- Produces: `PronunciationResult(score: float, feedback: str, model: str)`
- Produces: `OllamaPort.evaluate_pronunciation(self, word: str, audio_bytes: bytes) -> PronunciationResult`
- Produces: `OllamaPort.health_check(self) -> bool` (keep)
- Produces: `FakeOllama(healthy: bool = True, score: float = 0.85)`

- [ ] **Step 1: Write failing test**

```python
from es_app.adapters.fake_ollama import FakeOllama

def test_fake_ollama_scores_when_healthy():
    fake = FakeOllama(healthy=True, score=0.9)
    assert fake.health_check() is True
    r = fake.evaluate_pronunciation("abandon", b"fake-audio")
    assert r.score == 0.9
    assert r.feedback
    assert 0.0 <= r.score <= 1.0

def test_fake_ollama_raises_when_unhealthy():
    fake = FakeOllama(healthy=False)
    assert fake.health_check() is False
    import pytest
    from es_app.errors import AppError
    with pytest.raises(AppError) as ei:
        fake.evaluate_pronunciation("abandon", b"x")
    assert ei.value.status_code == 503
    assert ei.value.code == "ollama_unavailable"
```

- [ ] **Step 2: Run test — expect FAIL** (module missing)

`pytest tests/test_fake_ollama_speech.py -v`

- [ ] **Step 3: Implement protocol + Fake + PronunciationResult**

- [ ] **Step 4: Run test — expect PASS**

- [ ] **Step 5: Commit**

```bash
git add src/es_app/adapters/protocols.py src/es_app/adapters/fake_ollama.py src/es_app/speech/models.py tests/test_fake_ollama_speech.py
git commit -m "feat: add FakeOllama pronunciation port for speech evaluation"
```

---

### Task 2: SpeechService + wire router (Fake by default in tests)

**Files:**
- Create: `src/es_app/speech/service.py`
- Modify: `src/es_app/speech/router.py`
- Modify: `src/es_app/main.py` (inject Fake or real client; dependency override pattern like other modules)
- Test: `tests/test_speech_api.py`

**Interfaces:**
- Consumes: `LexiconStore.get_by_id`, `OllamaPort`, sqlite conn for progress insert
- Produces: `SpeechService.evaluate(word_id: int, audio_bytes: bytes) -> PronunciationResult`
- Router: `POST /speech/evaluate` multipart fields `word_id`, `audio`

- [ ] **Step 1: Failing API tests**

```python
def test_speech_evaluate_200_with_fake(data_dir, monkeypatch):
    # create_app with FakeOllama healthy; seed words; POST multipart
    # assert 200, score in body, progress_events kind=speech count += 1

def test_speech_evaluate_503_when_unhealthy(data_dir, monkeypatch):
    # FakeOllama(healthy=False); assert 503 + code/message/details

def test_speech_evaluate_400_without_audio(data_dir, monkeypatch):
    # missing file -> 400 invalid_speech_request
```

- [ ] **Step 2: Implement service + router + main wiring**

Progress insert (same table as study):

```sql
INSERT INTO progress_events(kind, word_id, payload_json, created_at)
VALUES ('speech', ?, ?, ?)
```

Payload: `{"score": ..., "feedback": ..., "model": ...}`

- [ ] **Step 3: pytest PASS for `tests/test_speech_api.py`**

- [ ] **Step 4: Commit**

```bash
git commit -m "feat: implement speech evaluate API with progress events"
```

---

### Task 2b: Q-PERF average ≤ 2s + timeout

**Files:**
- Modify: `src/es_app/config.py` — `speech_timeout_sec: float = 2.0` (`SPEECH_TIMEOUT_SEC`)
- Modify: `src/es_app/speech/service.py` / ollama client — enforce timeout
- Test: `tests/test_speech_perf.py`

- [ ] **Step 1: Failing perf test**

```python
import statistics
import time

def test_speech_evaluate_mean_latency_under_2s(client_with_fake_speech):
    samples = []
    for _ in range(5):
        t0 = time.perf_counter()
        # POST /speech/evaluate with tiny fixture bytes
        r = client_with_fake_speech.post(...)
        assert r.status_code == 200
        samples.append(time.perf_counter() - t0)
    assert statistics.mean(samples) <= 2.0
```

- [ ] **Step 2: Timeout test** — Fake/mock that sleeps >2s → 503

- [ ] **Step 3: Implement timeout budget + PASS tests + commit**

```bash
git commit -m "test: enforce speech evaluate mean latency <= 2s and timeout"
```

---

### Task 3: Real Ollama adapter (best-effort JSON)

**Files:**
- Create: `src/es_app/adapters/ollama_client.py`
- Modify: `src/es_app/config.py` — add `ollama_speech_model: str` env `OLLAMA_SPEECH_MODEL` default `llama3.2`
- Modify: `src/es_app/main.py` — if `ES_SPEECH_FAKE=1` or health fails at call-time, behavior already 503; prefer construct `OllamaClient(settings)` for runtime
- Test: `tests/test_ollama_client_parse.py` (unit-test response JSON parsing with httpx mock / fake transport — no live Ollama required)

**Interfaces:**
- `OllamaClient.evaluate_pronunciation`: POST `{host}/api/generate` with prompt asking for JSON `{"score":0-1,"feedback":"..."}`; on network/parse/health failure raise `AppError(..., 503, code=ollama_unavailable)`

- [ ] **Step 1–4: TDD parse + error mapping; commit**

```bash
git commit -m "feat: add OllamaClient adapter for pronunciation scoring"
```

---

### Task 4: Progress summary optional speech count (minimal)

**Files:**
- Modify: `src/es_app/progress/service.py` — add `speech_attempts: int = 0` to `ProgressSummary`
- Modify: `static/app.js` progress render to show 发音次数 if present
- Test: extend `tests/test_progress.py`

- [ ] Implement + commit

```bash
git commit -m "feat: include speech_attempts in progress summary"
```

---

### Task 5: Web UI record + upload

**Files:**
- Modify: `static/index.html` — under study area: buttons「开始录音」「停止并评测」, `#speech-result`
- Modify: `static/app.js` — MediaRecorder → FormData `word_id` + `audio` → POST `/speech/evaluate`; show score/feedback; on 503 toast only
- Test: `e2e/system.spec.ts` — with `ES_SPEECH_FAKE=1` in playwright webServer env: after plan+study card visible, if UI allows upload of fixture audio file as fallback (file input `#speech-audio-file`) prefer **fixture upload** for stable e2e (avoid flaky mic permissions)

**Recommended UI for e2e stability:** primary path = file input `tests/fixtures/speech_sample.webm` (commit a tiny silent/minimal webm) + optional mic button.

- [ ] Add fixture + Playwright test `S-SPEECH: upload audio → score or 503 handled`
- [ ] Ensure existing e2e still green with Fake healthy in e2e env

```bash
git commit -m "feat: add speech evaluate UI and Playwright coverage"
```

---

### Task 6: Acceptance matrix + full gates (not pytest-only)

**Files:**
- Create: `docs/superpowers/qa/acceptance-pronunciation-matrix.md`（轴 F + Q-REL + **Q-PERF**；其余 DFX BLOCK）
- Update: `docs/superpowers/plans/2026-07-24-pronunciation.md` pointer
- Run **both**:

```powershell
$env:PYTHONPATH = "$PWD\src"; pytest -q
npm run test:e2e
```

- [ ] Matrix lists Q-PERF mean≤2s with evidence pointer to `test_speech_perf.py`
- [ ] **Do not** mark CLEAR if only pytest green
- [ ] Commit docs + evidence summary

---

### Task 7: Review / merge prep

- [ ] `git log master..HEAD --oneline`
- [ ] Human H-SPEC on design + H-AC on pronunciation matrix
- [ ] Merge `--no-ff` to master when approved（或 PR）

---

## Spec coverage self-check

| Design § | Task |
|----------|------|
| Goal / stub→real API | T1–T2 |
| OllamaPort + Fake | T1 |
| 503 fail-closed | T2 |
| **Q-PERF mean ≤2s + timeout** | **T2b** |
| progress speech | T2 / T4 |
| Web record/upload | T5 |
| Tests dual-axis + e2e | T5–T6 |
| No Windows Ollama install | Global + T3 |
| **No pytest-only done claim** | Global + T6 |

## Out of scope (explicit)

Huawei UI, Vision OCR, full TOEFL speaking, Windows Ollama install, performance SLO.
