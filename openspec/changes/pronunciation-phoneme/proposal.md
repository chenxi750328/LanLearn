# pronunciation-phoneme

## Why

2026-07-28 H-AC 打回启发式/`Audio size` 假评测。原始需求为真听音 + **音素级**发音质量（B），本机 GPU 优先、云可选兜底（C），质量不降级。

## What Changes

- 新 `PronunciationPort` + `LocalWhisperAlignEngine`（faster-whisper **large-v3** CUDA → 音素对齐打分）
- 可选 `CloudPronunciationEngine`；`Composite` auto：本机→云
- API 增加 `engine` / `details`；错误码 `speech_engine_unavailable` / `speech_timeout`
- 删除 Ollama 启发式发音路径；`ES_SPEECH_FAKE` 仅测试，启动脚本默认关
- Q-PERF：热路径 P50 ≤ 12s（作废旧 ≤2s）
- 人审卡点：H-SPEC-1/2、**H-TEST（用例）**、H-AC-1/2、H-MERGE、H-ARCH

## Non-Goals

- 启发式 MVP、完整托福口语套题、华为 UI、Windows 再装 Ollama
- 为刷 P50 默认降为 tiny/base
- 云作为质量更高的主路径（云仅兜底）

## Human gates（停等原话）

| 卡点 | 通过原话 |
|------|----------|
| H-SPEC-2 | `计划批准` |
| H-TEST | `发音用例通过` |
| H-AC-1 | `发音完备度通过` |
| H-AC-2 | `发音验收通过` |
| H-MERGE | `合入：no-ff` / `合入：PR` / `暂缓合入` |
| H-ARCH | `允许归档` |

## References

- Design: `docs/superpowers/specs/2026-07-28-pronunciation-phoneme-design.md`
- Plan: `docs/superpowers/plans/2026-07-28-pronunciation-phoneme.md`
- Supersedes open change: `openspec/changes/pronunciation/`（启发式）
