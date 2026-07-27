# 发音评测 — 完备度（功能 × DFX）

**特性：** pronunciation · **枝：** `feat/pronunciation`  
**H-SPEC-1/2：** 设计+计划已批准 2026-07-27

## 0. 总览（人审）

| 项 | 值 |
|----|-----|
| 代理门禁 | A8 APPROVE · A9 三证绿 · A10 Playwright CLEAR · A12 CLEAR |
| pytest | **50 passed** |
| Playwright | **9 passed** |
| 请你 | 回 `发音完备度通过` / `发音验收通过` 或 `打回：…` |

## 轴 F

| 场景 | 证据 | 状态 |
|------|------|------|
| 上传出分 | test_speech + S-SPEECH | PASS |
| 400 无音频/坏 word_id | test_speech | PASS |
| 503 不可用/超时 | test_speech + S-SPEECH-503 | PASS |
| progress / speech_attempts | test_speech_attempts… | PASS |
| 启发式 UI 说明 | `#speech-disclaimer` + e2e | PASS |
| 主路径不回归 | S-05..S-08 | PASS |

## 轴 Q

| DFX | 状态 |
|-----|------|
| Q-REL | PASS |
| Q-PERF 平均≤2s | PASS（`test_speech_evaluate_mean_latency_under_2s`） |
| 其余 | BLOCK |

## 证据指针

- A9：`2026-07-27-pronunciation-a9-evidence.md`（将随补丁更新）  
- A8：`2026-07-27-pronunciation-a8-review.md`  
- A10/A12：`2026-07-27-pronunciation-a10-a12.md`
