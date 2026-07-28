# 发音音素 — 完备度（功能 × DFX）· H-AC-1

**特性：** pronunciation-phoneme · **枝：** `feat/pronunciation-phoneme`  
**纠正：** 先前 Fake/Stub 冒充实测已作废。下列以 **4090 + large-v3 真跑** 为准。

## 0. 总览（人审）

| 项 | 值 |
|----|-----|
| **代理自评** | LIVE-01/02/03 **已实测通过**（见 live-evidence JSON） |
| Fake/Playwright | 仅契约/UI，不计入真听音 |
| 请你 | `发音完备度通过` / `打回：…` |

### 实测清单

| ID | 要求 | 状态 | 证据 |
|----|------|------|------|
| LIVE-01 | Fake=0；GPU Whisper large-v3 对真实 wav 出分 | **PASS** | `engine=local_whisper_align`；hyp=`Abandon.`；score=1.0 |
| LIVE-02 | 同目标词好读 score > 错读 | **PASS** | abandon wav **1.0** > banana wav **0.43** |
| LIVE-03 | 热路径 ≥5 次 P50 ≤ 12s | **PASS** | P50=**0.275s**（samples≈0.26–0.30s） |
| AUTO-01 | pytest | 61 passed（契约） | 终端 |
| AUTO-02 | Playwright Fake webServer | 9 passed（UI） | 终端 |

机器：RTX 4090 · `fake: false` · 模型路径见 JSON。  
原始数字：`docs/superpowers/qa/2026-07-28-pronunciation-phoneme-live-evidence.json`

---

## 轴 F / Q（摘要）

真听音 OR / 方向性 / Q-PERF 以 LIVE 为准 **PASS**。  
未承诺 DFX 仍 BLOCK。
