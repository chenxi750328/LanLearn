# A8 Code Review — feat/pronunciation-phoneme

**日期：** 2026-07-28  
**范围：** `master...feat/pronunciation-phoneme`  
**审查：** [A8 reviewer](6c5f20c0-827c-406e-a02f-31562f18ad33) + 主代理修 nits

## Verdict

**APPROVE**（初评 APPROVE-WITH-NITS；Important 已同回合修补）

## Critical

无

## Important → 已修

| 项 | 修复 |
|----|------|
| ffmpeg 超时码 | `TimeoutExpired` → `speech_timeout` |
| 云引擎假 healthy | `health_check` 恒 False直至实现 |
| G2P 字母降级 | 无法得 IPA 则 ValueError / 503，禁止字母冒充 |
| UI 音素细节 | 展示 aligned_errors / target_phonemes |
| e2e 503 码 | mock `speech_engine_unavailable` |
| CUDA 硬编码 | `WHISPER_DEVICE` 可配 |

## 复测

- pytest 见 A9  
- Playwright 见 A9/A10  

## Minor（不挡）

- ThreadPool 每请求新建；progress 未存 details；GPU P50 live 证据另附
