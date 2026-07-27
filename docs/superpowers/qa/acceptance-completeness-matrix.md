# LanLearn MVP — 验收完备度（功能 × DFX）

> **刷新：** 2026-07-27（GAP 补齐后）  
> **人评：** 轴表；回 `完备度通过` 或 `打回：AC-…`  
> **人不读：** pytest/e2e 源码。

**正交：** 轴 F = OR/FT/SR/AR；轴 Q = DFX。未承诺 DFX → BLOCK。

---

## 0. 总览 + 代理自评

| 项 | 值 |
|----|-----|
| **代理自评结论** | **PASS**（原 6 项 GAP 已补齐并自动化） |
| 轴 F | PASS |
| 轴 Q | PASS-with-BLOCK（未承诺 DFX 显式 BLOCK） |
| 一票否决 | 未触发 |
| 证据 | pytest **40** · Playwright **7** |

### 原 GAP → 关闭

| GAP-ID | 关闭证据 |
|--------|----------|
| G-ARCH-AUTO | `tests/test_architecture.py` 包结构 + 领域禁 OCR import |
| G-WORD-VALID | `WordCandidate.word` min_length=1；缺字段/空串 ValidationError |
| G-HTTP-EMPTY | `POST /plans` 空库 → 400 + ErrorBody |
| G-SVC-CONTRACT | speech 503 断言 `code/message/details` |
| G-L3-FLASH | UI「开始闪卡背词」+ e2e S-05b |
| G-L3-TXT | e2e S-09b |

---

## 1. 用例清单

### 轴 F

| AC-ID | 层 | 场景 | 状态 |
|-------|----|------|------|
| AC-F-01…07 | OR | 计划/导入/背词/模考/进度/无发音主路径 | PASS |
| AC-F-08 | OR | 真机发音 | **BLOCK** B-SPEECH |
| AC-F-09 | OR | OpenSpec 归档 | PASS |
| AC-F-10 | FT | 空词库拒建计划（HTTP 400） | PASS |
| AC-F-11…15 | FT | 种子/持久/exam/progress/UI | PASS |
| AC-F-16 | FT | 分包边界自动测 | PASS |
| AC-F-17…18 | FT | UI HTTP / Schema | PASS |
| AC-F-19 | FT | 领域不直连 OCR（AST 门禁） | PASS |
| AC-F-20…28 | FT/SR | speech 503 + 稳定 API | PASS |
| AC-F-29 | AR | 两种题型 | PASS |
| AC-F-30 | AR | flashcard（L1 + **L3**） | PASS |
| AC-F-31 | AR | CSV/TXT（L1 + **L3 TXT**） | PASS |
| AC-F-32 | AR | 干扰项不足失败 | PASS |

### 轴 Q

| AC-ID | DFX | 状态 |
|-------|-----|------|
| AC-Q-01…03 | Q-REL 降级 | PASS |
| AC-Q-04 | Q-AVL | PASS |
| AC-Q-05…06 | Q-SVC（/docs + ErrorBody 契约） | PASS |
| AC-Q-07 | Q-CMP Win Web | PASS |
| AC-Q-08…12 | 华为/安全/性能/扩展/观测 | **BLOCK** |

**覆盖：** 轴 F 落点齐；轴 Q 承诺项 100%；未承诺 BLOCK 齐。

---

## 2. BLOCK（不算漏测）

B-SPEECH · B-HUAWEI · B-SRS · B-CRAWL · B-CLOUD · B-SEC · B-PERF · B-SCA · B-OBS

---

## 3. 请你裁定

代理自评：**PASS**（GAP 已关）。

- `完备度通过` / `验收通过`
- 或 `打回：AC-…`
