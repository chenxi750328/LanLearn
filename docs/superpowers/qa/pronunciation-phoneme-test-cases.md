# 发音音素评测 — 测试用例（H-TEST 人审）

**特性：** pronunciation-phoneme  
**设计：** `docs/superpowers/specs/2026-07-28-pronunciation-phoneme-design.md`  
**计划：** `docs/superpowers/plans/2026-07-28-pronunciation-phoneme.md`  
**人审：** 请回 `发音用例通过` 或 `打回：TC-ID`  
**材料规则：** 只审本表；不要求读 pytest / Playwright 源码。

## §0 给人看

| 项 | 内容 |
|----|------|
| 覆盖目标 | 真听音 + 音素对齐；方向性；400/503；非 Fake 默认；P50；进度事件；主路径不回归 |
| 代理建议 | 下表 9 条为**最低必过**；可增不可默删 |
| 请你 | `发音用例通过` / `打回：TC-xx` |

## 用例表

| TC-ID | 轴 | 场景 | 前置 | 步骤要点 | 期望 |
|-------|----|------|------|----------|------|
| TC-F-01 | F-OR | 真音频出分 | 本机引擎可用（或测用 StubAsr 映射到本机引擎契约）；有词条+音标 | 对目标词提交非空音频 | 200；`score`∈[0,1]；`feedback` 含音素向说明；`engine=local_whisper_align`；`details` 含 hypothesis / target_phonemes |
| TC-F-02 | F-OR | 好读优于错读 | 同词；好读/错读夹具或 StubAsr「正确词/错误词」 | 两次 evaluate 同 `word_id` | good.`score` **严格大于** bad.`score` |
| TC-F-03 | F-SR | 坏请求 | 服务已起 | 无音频，或非法 `word_id` | 400；`code=invalid_speech_request` |
| TC-F-04 | F-OR / Q-REL | 引擎不可用 | 引擎 health=false，无云兜底 | 提交合法音频；另可开背词 | 503；`speech_engine_unavailable`；背词/模考仍可用 |
| TC-F-05 | F-SR / Q-REL | 超时 | 引擎故意慢于 `SPEECH_TIMEOUT_SEC` | 提交音频 | 503；`speech_timeout` |
| TC-F-06 | F-OR | UI 与主路径 | Web UI | 建计划→第5节发音；文案检查；背词仍可点 | 无「启发式」文案；可提交评测；背词/模考不回归 |
| TC-F-07 | F-OR | 进度记账 | 评测成功一次 | 调 progress / 刷新进度 | `kind=speech` 事件或 `speech_attempts` 增加 |
| TC-Q-REL-01 | Q-REL | Fake 非默认 | 清环境 | 按 `start.ps1` 正常启动（不手动开 Fake） | 默认走真引擎路径配置；脚本不设 `ES_SPEECH_FAKE=1` |
| TC-Q-PERF-01 | Q-PERF | 热路径性能 | WSL GPU；`large-v3`；已暖机 | `SpeechService.evaluate` 连续 ≥5 次计时 | **P50 ≤ 12s**；默认模型仍为 large-v3（不得为刷分改 tiny） |

## 自动化映射（实现后由代理填，人审可不看）

| TC-ID | 拟定映射 |
|-------|----------|
| TC-F-01 | `tests/test_speech.py` / local engine unit |
| TC-F-02 | `tests/test_local_whisper_align.py` + `@pytest.mark.gpu` 可选 |
| TC-F-03–05 | `tests/test_speech.py` |
| TC-F-06 | `e2e/system.spec.ts` S-SPEECH* |
| TC-F-07 | progress 断言 |
| TC-Q-REL-01 | config / start.ps1 检查测 |
| TC-Q-PERF-01 | `tests/test_speech_perf.py` `@pytest.mark.gpu` |

## 明确不测（本变更）

- 完整托福口语套题、华为端、云引擎分数与本机标度一致性（云仅兜底冒烟即可）
