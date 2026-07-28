# 发音音素评测 — 测试用例（H-TEST · 双轴完备度）

**特性：** pronunciation-phoneme · **枝：** `feat/pronunciation-phoneme`  
**设计：** `docs/superpowers/specs/2026-07-28-pronunciation-phoneme-design.md`  
**计划：** `docs/superpowers/plans/2026-07-28-pronunciation-phoneme.md`  
**正交：** 轴 F = OR/FT/SR/AR；轴 Q = DFX。未承诺 DFX → **BLOCK 行**（算覆盖，禁止省略）。  
**人审：** 回 `发音用例通过` 或 `打回：TC-ID` / `打回：分母-ID`  
**人不读：** pytest / Playwright 源码。

---

## §0 完备度总览（给人看）

| 项 | 值 |
|----|-----|
| **代理自评** | 轴 F / 轴 Q 分母已列齐；本表为**用例设计**（实现前状态均为「未测」） |
| 轴 F | N_f=**16** · 已绑定 TC（含负路径）=**16** · 覆盖率设计目标 **100%** |
| 轴 Q | 承诺项=**4**（Q-REL×2 场景 + Q-PERF×2）已绑 TC；未承诺=**5** 均有 BLOCK |
| 一票否决检查 | V-Q1/V-Q2/V-Q3：**未触发**（承诺项均有 TC；未用「功能条数多」冒充 DFX） |
| 请你 | `发音用例通过` / `打回：…` |

### 分母来源（设计追溯 — 完备度排查底表）

#### 轴 F 分母（N_f=16）

| 分母-ID | 层 | 设计出处 | 绑定 TC |
|---------|----|----------|---------|
| D-OR-01 | OR | §1/§3 真听音出分 + 音素向 feedback | TC-PP-01 |
| D-OR-02 | OR | §3 方向性 good > bad | TC-PP-02 |
| D-OR-03 | OR | §1/§6 UI 录音或上传可评测 | TC-PP-03 |
| D-OR-04 | OR | §1 progress `kind=speech` | TC-PP-04 |
| D-OR-05 | OR | §1/§6 主路径不因发音失败而挂 | TC-PP-05 |
| D-FT-01 | FT | §2/§4 LocalWhisperAlign 真解码+对齐（禁 size 启发式） | TC-PP-06 |
| D-FT-02 | FT | §4/计划 默认 `WHISPER_MODEL=large-v3` | TC-PP-07 |
| D-FT-03 | FT | §4 Composite：本机优先，云仅兜底 | TC-PP-08 |
| D-FT-04 | FT | §2 **禁止** Ollama/启发式挂产品路径 | TC-PP-09 |
| D-FT-05 | FT | §6 文案非「启发式」 | TC-PP-10 |
| D-SR-01 | SR | §5 成功 200 + engine/details 契约 | TC-PP-01 |
| D-SR-02 | SR | §5 400 `invalid_speech_request` | TC-PP-11 |
| D-SR-03 | SR | §5 503 `speech_engine_unavailable` | TC-PP-12 |
| D-SR-04 | SR | §5 503 `speech_timeout` | TC-PP-13 |
| D-AR-01 | AR | §4/§7 phoneme align 分数公式/音素列表 | TC-PP-14 |
| D-AR-02 | AR | §2 Fake **仅**测试；与人验收隔离 | TC-PP-15 |

#### 轴 Q — 已承诺（必须 TC）

| DFX | 设计出处 | 绑定 TC |
|-----|----------|---------|
| Q-REL | §7 宕机/超时 fail-closed；主路径可用 | TC-PP-12, TC-PP-13, TC-PP-05 |
| Q-REL | §1/§6 Fake 非默认 / start 不默认 Fake | TC-PP-16 |
| Q-PERF | §7 热路径 P50 ≤ 12s | TC-PP-17 |
| Q-PERF | §7 默认模型档位门禁（禁 tiny/base） | TC-PP-07 |

#### 轴 Q — 未承诺（必须 BLOCK，禁止省略）

| BLOCK-ID | DFX | 理由 |
|----------|-----|------|
| B-Q-SEC | Q-SEC | 本机单用户无账号；威胁模型未承诺 |
| B-Q-SCA | Q-SCA | 无容量/水平扩展目标 |
| B-Q-OBS | Q-OBS | 无 metrics/trace 承诺 |
| B-Q-CMP | Q-CMP | 仅承诺 Chromium webm MVP；多浏览器后置 |
| B-Q-AVL | Q-AVL | 起服属平台；本特性以引擎 503 降级覆盖 |

---

## §1 用例清单（P0）

| TC-ID | 轴 | 层 | DFX-ID | 类型 | 场景（一句话） | 期望（可观测） | 状态 |
|-------|----|----|--------|------|----------------|----------------|------|
| TC-PP-01 | F+Q | OR/SR | - | 功能/接口 | 真音频 → 本机引擎出分 | 200；score∈[0,1]；音素向 feedback；`engine=local_whisper_align`；`details.hypothesis`+`target_phonemes` | 未测 |
| TC-PP-02 | F | OR | - | 功能 | 同词好读 vs 错读 | good.score **>** bad.score | 未测 |
| TC-PP-03 | F | OR | - | 功能 | UI 第5节选词+录音或上传+提交 | 可见得分区；无「启发式」 | 未测 |
| TC-PP-04 | F | OR | - | 功能 | 成功后进度 | `speech` 事件或 `speech_attempts`↑ | 未测 |
| TC-PP-05 | F+Q | OR | Q-REL | 可靠降级 | 发音 503 时仍可背词/模考 | 背词区可用；模考可开 | 未测 |
| TC-PP-06 | F | FT/AR | - | 功能 | 引擎路径吞真实音频（非 byte-length） | 同 size 不同内容 → 分数/hypothesis 可区分；或 ASR Stub 注入文本驱动对齐 | 未测 |
| TC-PP-07 | F+Q | FT | Q-PERF | 性能/配置 | 默认模型档 | settings/`WHISPER_MODEL` 默认 **large-v3**；文档与 start 不引导 tiny | 未测 |
| TC-PP-08 | F | FT | - | 功能 | auto：本机挂 → 有云则云；无云 503 | `engine` 反映实际；无密钥时不上云装成功 | 未测 |
| TC-PP-09 | F | FT | - | 失败/边界 | 产品路径无启发式 Ollama 发音 | `OllamaClient` 无 evaluate 发音挂载；或架构测断言 speech 不依赖 OllamaPort.evaluate | 未测 |
| TC-PP-10 | F | FT | - | 功能 | UI 文案 | 含「Whisper」或「音素对齐」类诚实说明；**不含**「启发式」 | 未测 |
| TC-PP-11 | F | SR | - | 接口/失败 | 无音频或坏 word_id | 400；`code=invalid_speech_request`；有 message/details 字段形 | 未测 |
| TC-PP-12 | F+Q | SR | Q-REL | 可靠降级 | 引擎不可用 | 503；`speech_engine_unavailable` | 未测 |
| TC-PP-13 | F+Q | SR | Q-REL | 可靠降级 | 超过 `SPEECH_TIMEOUT_SEC` | 503；`speech_timeout` | 未测 |
| TC-PP-14 | F | AR | - | 单元 | phoneme 对齐打分 | 完美对齐 score=1；替换错误 score&lt;1；feedback 非空 | 未测 |
| TC-PP-15 | F | AR | - | 单元 | Fake 仅测试 | Fake 可单测出分；**人验收步骤要求 Fake=0**（见 how-to） | 未测 |
| TC-PP-16 | Q | - | Q-REL | 可靠/配置 | `start.ps1` 不默认 Fake | 脚本无 `ES_SPEECH_FAKE=1` 默认赋值 | 未测 |
| TC-PP-17 | Q | - | Q-PERF | 性能 | GPU 热路径 | 暖机后 ≥5 次；**P50 ≤ 12s** | 未测 |

**音标边界（并入 SR 失败，不另占分母）：** phonetic 与 g2p 皆空 → 走 TC-PP-11（400）。

---

## §2 追溯矩阵（用例 × 分母）

| 分母-ID | TC-ID | 状态 |
|---------|-------|------|
| D-OR-01 | TC-PP-01 | 未测 |
| D-OR-02 | TC-PP-02 | 未测 |
| D-OR-03 | TC-PP-03 | 未测 |
| D-OR-04 | TC-PP-04 | 未测 |
| D-OR-05 | TC-PP-05 | 未测 |
| D-FT-01 | TC-PP-06 | 未测 |
| D-FT-02 | TC-PP-07 | 未测 |
| D-FT-03 | TC-PP-08 | 未测 |
| D-FT-04 | TC-PP-09 | 未测 |
| D-FT-05 | TC-PP-10 | 未测 |
| D-SR-01 | TC-PP-01 | 未测 |
| D-SR-02 | TC-PP-11 | 未测 |
| D-SR-03 | TC-PP-12 | 未测 |
| D-SR-04 | TC-PP-13 | 未测 |
| D-AR-01 | TC-PP-14 | 未测 |
| D-AR-02 | TC-PP-15 | 未测 |
| Q-REL（降级） | TC-PP-05/12/13 | 未测 |
| Q-REL（非 Fake 默认） | TC-PP-16 | 未测 |
| Q-PERF（P50） | TC-PP-17 | 未测 |
| Q-PERF（模型档） | TC-PP-07 | 未测 |
| B-Q-SEC…AVL | （BLOCK 表） | BLOCK |

---

## §3 自动化映射（实现后填；人审可不看）

| TC-ID | 拟定 |
|-------|------|
| TC-PP-01/04/11–13 | `tests/test_speech.py` |
| TC-PP-02/06/14 | `tests/test_phonemes.py` + `test_local_whisper_align.py` |
| TC-PP-03/05/10 | `e2e/system.spec.ts` |
| TC-PP-07/09/16 | config / 架构 / start.ps1 测 |
| TC-PP-08 | composite 单测 |
| TC-PP-15 | Fake 单测 + how-to-accept |
| TC-PP-17 | `tests/test_speech_perf.py` `@pytest.mark.gpu` |

---

## §4 明确不做（非漏测）

完整托福口语套题 · 华为 UI · 云/本机分数标度强一致 · 多浏览器矩阵（见 B-Q-CMP）
