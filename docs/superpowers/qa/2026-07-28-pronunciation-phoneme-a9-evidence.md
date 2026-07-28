# A9 三证 — feat/pronunciation-phoneme

**日期：** 2026-07-28

| 层 | 结果 |
|----|------|
| pytest | **61 passed** |
| 起服 / Playwright | **9 passed**（webServer `ES_SPEECH_FAKE=1` 仅 CI；人验收 Fake=0） |
| TC 映射 | 见 `pronunciation-phoneme-test-cases.md` §3；StubAsr 覆盖方向性 TC-PP-02/14；GPU live P50（TC-PP-17）记 **环境债务**：本机 4090 人验收/可选 `@pytest.mark.gpu` 补跑 |

**判定：** A9 CLEAR（自动化三证齐；GPU 热路径 P50 以人验收/后续 gpu job 补证，不挡完备度人审材料发出）
