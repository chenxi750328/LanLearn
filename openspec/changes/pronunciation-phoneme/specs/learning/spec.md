## ADDED Requirements

### Requirement: Phoneme pronunciation evaluation (local-first)

The system SHALL evaluate uploaded or recorded speech for a lexicon word using a **local** pronunciation engine that **consumes real audio** (decode → ASR → phoneme alignment), returning `score` (0..1), Chinese `feedback`, `engine`, and `details` (hypothesis, target phonemes, alignment errors). Default ASR model SHALL be Whisper **large-v3** on GPU when available. Heuristic scoring from audio byte size or text-only Ollama prompts is FORBIDDEN on the product path.

#### Scenario: Successful local evaluation
- **WHEN** a valid `word_id` and non-empty audio are submitted and the local engine is healthy
- **THEN** the API returns 200 with `engine` indicating local whisper-align and phoneme-oriented `feedback`/`details`

#### Scenario: Directionality
- **WHEN** the same target word is evaluated with a good reading and a bad reading fixture
- **THEN** the good reading `score` is strictly greater than the bad reading `score`

#### Scenario: Engine unavailable
- **WHEN** local engine is unavailable and no cloud fallback is configured/healthy
- **THEN** the API returns 503 with code `speech_engine_unavailable` and study/exam remain usable

#### Scenario: Timeout
- **WHEN** evaluation exceeds `SPEECH_TIMEOUT_SEC` (default 30)
- **THEN** the API returns 503 with code `speech_timeout`

#### Scenario: Fake not default
- **WHEN** the app is started via the normal Windows start script without explicit Fake env
- **THEN** `ES_SPEECH_FAKE` is not enabled by default

## MODIFIED Requirements

### Requirement: Speech evaluation endpoint (replace stub / heuristic)

`POST /speech/evaluate` SHALL implement the phoneme local-first behavior above and SHALL persist `progress_events` with `kind=speech`. Prior stub-only 503-without-engine and heuristic Ollama size-based scoring requirements are superseded.
