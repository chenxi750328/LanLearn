# 发音音素 — 完备度（功能 × DFX）· H-AC-1

**特性：** pronunciation-phoneme · **枝：** `feat/pronunciation-phoneme`  
**H-SPEC-1/2 / H-TEST：** CLEAR（2026-07-28）  
**用例表：** `pronunciation-phoneme-test-cases.md`

## 0. 总览（人审）

| 项 | 值 |
|----|-----|
| 代理门禁 | A8 APPROVE · A9 61/9 · A10 Playwright CLEAR · A12 CLEAR |
| 轴 F | 分母 16 已绑 TC；自动化覆盖 Stub/Fake/契约；真 GPU 听音见 how-to |
| 轴 Q | Q-REL/Q-PERF 有 TC；未承诺 DFX 均 BLOCK |
| GPU P50 | 自动化未跑 live；人验收补验或记债务 |
| 请你 | **`发音完备度通过`** 或 **`打回：F-/Q-/分母-ID`** |

## 轴 F（摘要）

| 分母类 | 状态 |
|--------|------|
| OR 真听音/方向性/UI/进度/主路径 | PASS（Stub+ e2e；真人麦待 H-AC-2） |
| FT 禁启发式 / large-v3 / composite stub | PASS |
| SR 200/400/503 | PASS |
| AR phoneme / Fake 隔离 | PASS |

## 轴 Q

| DFX | 状态 |
|-----|------|
| Q-REL | PASS |
| Q-PERF 档位 large-v3 | PASS |
| Q-PERF P50≤12s GPU | **债务**（人验收/gpu job） |
| 其余 SEC/SCA/OBS/CMP/AVL | BLOCK（设计未承诺） |
