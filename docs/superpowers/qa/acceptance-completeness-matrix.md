# LanLearn MVP — 验收完备度（功能 × DFX）· 刷新稿

> **刷新：** 2026-07-27（代理自评后）  
> **人评：** 轴表 + §自评；回 `完备度通过` 或 `打回：AC-…` / `F-…` / `Q-…` / `G-…`  
> **人不读：** pytest/e2e 源码。

**正交：** 轴 F = OR/FT/SR/AR（SPEC 分层）；轴 Q = DFX。未承诺 DFX → BLOCK。

---

## 0. 总览 + 代理自评（先看）

| 项 | 值 |
|----|-----|
| **代理自评结论** | **PASS-with-GAP**（可验收；有 5 处浅/弱覆盖，见 §自评） |
| 轴 F | PASS-with-GAP |
| 轴 Q | PASS-with-BLOCK（承诺项齐；未承诺已 BLOCK） |
| 一票否决 V-F1/V-Q1/V-Q2/V-X1 | **未触发** |
| 建议人审动作 | 接受 GAP → `完备度通过`；不接受 → 按 GAP-ID 打回 |

### 代理自评（诚实分）

| 维度 | 自打分 | 说明 |
|------|--------|------|
| 轴 F 主闭环（计划→背词→模考→进度→导入） | ★★★ | L2+L3 实锤 |
| 轴 F 架构/隔离类 FT | ★★ | 包结构/Adapter 隔离**无自动门禁**，靠目录与 import 抽查 |
| 轴 F 负路径 | ★★ | 空库 400 在 **service 层**；缺独立「空库开考」HTTP/UI 条 |
| 轴 Q 已承诺（REL/AVL/SVC/CMP-Win） | ★★★ / ★★ | REL/AVL 实锤；SVC 错误体靠 AppError+empty_lexicon，**无独立契约用例** |
| 轴 Q 未承诺 | BLOCK 齐全 | 不算漏测 |
| 整体可给人签字吗？ | **可以，附 GAP 清单** | 不建议标「完美 100% 无条件 PASS」 |

**自评一句话：** 托福主路径与承诺降级够格验收；架构类 FT、部分负路径、L3 模式覆盖偏浅——已标 GAP，不藏。

---

## 1. 用例清单（刷新 · 给人扫）

每条 = 一条「验收用例」；状态来自现有自动化/文档证据（本轮未改产品码）。

### 轴 F — 功能

| AC-ID | 层 | 场景（人话） | 期望 | 证据层 | 状态 |
|-------|----|--------------|------|--------|------|
| AC-F-01 | OR | 创建托福计划并见每日任务 | 计划含 toefl、背词/模考可点 | L2+L3 | PASS |
| AC-F-02 | OR | CSV 导入预览并确认入库 | 提示入库成功 | L2+L3 | PASS |
| AC-F-03 | OR | 图片 OCR 出候选或降级提示 | 不白屏 | L2+L3 | PASS |
| AC-F-04 | OR | 背至少一题有对错反馈 | 反馈可见 | L2+L3 | PASS |
| AC-F-05 | OR | 模考提交出分（≥2 题型能力） | 有得分；题型在 AR 验两种 | L1+L2+L3 | PASS |
| AC-F-06 | OR | 刷新进度有背词/模考统计 | 数字合理 | L2+L3 | PASS |
| AC-F-07 | OR | 无发音时主路径仍可用 | speech 503，UI 不挂 | L2+L3 | PASS |
| AC-F-08 | OR | 真机发音独立验收 | — | — | **BLOCK** B-SPEECH |
| AC-F-09 | OR | OpenSpec foundation→slice 归档 | 主规格在 archive | 文档 | PASS |
| AC-F-10 | FT | 空词库拒建计划 | 400 empty_lexicon | L1 service | PASS★★ |
| AC-F-11 | FT | 内置词库种子 ≥20 | 首次启动有词 | L1 | PASS |
| AC-F-12 | FT | study 会话可持久 | 跨连接续答 | L1+L2 | PASS |
| AC-F-13 | FT | exam 出分含 wrong 回链字段 | score/total 等 | L1+L2 | PASS |
| AC-F-14 | FT | progress 聚合 + weak 词 | summary 字段齐 | L1+L2 | PASS |
| AC-F-15 | FT | UI 挂 `/ui` 且 API 不被挡 | `/ui` 200 + API 可用 | L2+L3 | PASS |
| AC-F-16 | FT | 分包边界存在 | plans…adapters 目录在 | 结构 | PASS★ |
| AC-F-17 | FT | UI 只走 HTTP | 静态 JS 调 `/…` API | 结构+e2e | PASS★★ |
| AC-F-18 | FT | Word 五字段 Schema | Schema/incomplete 测 | L1 | PASS★★ |
| AC-F-19 | FT | 领域不直连具体 OCR | study/exam/plans 无 tesseract import | **抽查** | PASS★ |
| AC-F-20 | FT | speech 未启用 → 503 非静默装 Ollama | 503 | L2+L3 | PASS |
| AC-F-21 | SR | POST/GET plans | 200 + 可查 | L2 | PASS |
| AC-F-22 | SR | GET lexicon/words | 列表非空（种子后） | L2 | PASS |
| AC-F-23 | SR | POST ingest/file+confirm | 入库 | L2+L3 | PASS |
| AC-F-24 | SR | POST ingest/image | 候选或空+提示 | L2+L3 | PASS |
| AC-F-25 | SR | study sessions + answer | 200 + 反馈 | L2+L3 | PASS |
| AC-F-26 | SR | exam sessions + submit | 得分 | L2+L3 | PASS |
| AC-F-27 | SR | GET progress/summary | 统计字段 | L2+L3 | PASS |
| AC-F-28 | SR | POST speech/evaluate | 503 | L2+L3 | PASS |
| AC-F-29 | AR | synonym_mcq + contextual_blank | 两种题型可建 | L1 | PASS |
| AC-F-30 | AR | flashcard 模式 | 单元可建会话 | L1 | PASS★★（L3 无） |
| AC-F-31 | AR | CSV 部分成功 / TXT / BOM | 解析测 | L1 | PASS★★（L3 仅 CSV） |
| AC-F-32 | AR | 干扰项池不足失败 | 抛错 | L1 | PASS |

### 轴 Q — DFX

| AC-ID | DFX | 设计承诺？ | 场景 | 期望 | 状态 |
|-------|-----|------------|------|------|------|
| AC-Q-01 | Q-REL | 是 | Ollama/发音不可用 | 主路径仍可用 | PASS |
| AC-Q-02 | Q-REL | 是 | OCR 空图/失败 | 有提示，不白屏 | PASS |
| AC-Q-03 | Q-REL | 是 | speech | 503 fail-closed | PASS |
| AC-Q-04 | Q-AVL | 是 | 起服 + 开 `/ui` + `/` 重定向 | 可学 | PASS |
| AC-Q-05 | Q-SVC | 部分 | `/docs` 可开 | OpenAPI 可浏览 | PASS |
| AC-Q-06 | Q-SVC | 部分 | 业务错误含 code | empty_lexicon 有 code | PASS★★ |
| AC-Q-07 | Q-CMP | 部分 | Windows + Chromium Web | e2e 绿 | PASS |
| AC-Q-08 | Q-CMP | 否（华为） | 华为客户端 | — | **BLOCK** B-HUAWEI |
| AC-Q-09 | Q-SEC | 否 | 鉴权/多租户 | — | **BLOCK** B-SEC |
| AC-Q-10 | Q-PERF | 否 | SLO/压测 | — | **BLOCK** B-PERF |
| AC-Q-11 | Q-SCA | 否（无容量目标） | 负载/扩展测 | — | **BLOCK** B-SCA |
| AC-Q-12 | Q-OBS | 否 | 指标/告警 | — | **BLOCK** B-OBS |

**计数（刷新）：**

| 集合 | N | M(PASS/BLOCK) | 覆盖 |
|------|---|---------------|------|
| 轴 F 清单 AC-F-01…32 | 32 | 31 PASS + 1 BLOCK | 100% 有落点 |
| 其中浅覆盖 ★/★★ | — | 见 GAP | 不挡签字建议 |
| 轴 Q 承诺项 AC-Q-01…07 | 7 | 7 PASS | 100% |
| 轴 Q 未承诺 BLOCK | 5 | 5 BLOCK | 100% 显式 |

---

## 2. GAP 清单（自评主动暴露）

| GAP-ID | 轴 | 问题 | 风险 | 代理建议 |
|--------|----|------|------|----------|
| G-ARCH-AUTO | F-FT | AC-F-16/19 无自动化（目录/import 抽查） | 低：结构稳定 | **接受**；或加 1 条 layout/import 测 |
| G-WORD-VALID | F-FT | 「缺 word 字段拒入池」无独立失败用例（仅 defaults/incomplete） | 中低 | **接受**或补 Schema Validation 负例 |
| G-HTTP-EMPTY | F-SR | 空库 400 未走 HTTP TestClient | 低 | **接受**或补 API 负例 |
| G-L3-FLASH | F-AR | L3 未点 flashcard | 低 | **接受**或补 e2e |
| G-L3-TXT | F-AR | L3 未传 TXT | 低 | **接受**或补 e2e |
| G-SVC-CONTRACT | Q-SVC | 错误体 `code/message/details` 无专用契约测 | 低 | **接受**或补 1 条 assert JSON 形 |

---

## 3. BLOCK 总表

| BLOCK-ID | 内容 | 挡 MVP？ |
|----------|------|----------|
| B-SPEECH | 真机发音评测 | 否 |
| B-HUAWEI | 华为客户端 | 否 |
| B-SRS / B-CRAWL / B-CLOUD | 设计非目标 | 否 |
| B-SEC / B-PERF / B-SCA / B-OBS | 未承诺 DFX | 否 |

---

## 4. §V 一票否决自检

| V# | 结果 |
|----|------|
| V-F1 承诺功能无 TC/BLOCK | 未触发 |
| V-Q1 承诺 DFX 无 TC/BLOCK | 未触发 |
| V-Q2 功能冒充 DFX | 未触发（分轴） |
| V-X1 假绿 | 未触发（本轮 collect 34；历史 e2e 5 绿） |

---

## 5. 证据指针

| 层 | 数量 / 位置 |
|----|-------------|
| L1/L2 | pytest **34** collected |
| L3 | Playwright **5**（`e2e/system.spec.ts`） |
| 规格 | `openspec/specs/{learning,architecture}`；设计 §9 / §2.1 / §5.5 / §6 |
| 可选冒烟 | [`acceptance-one-pager.md`](./acceptance-one-pager.md) |

---

## 6. 请你裁定

代理自评：**PASS-with-GAP，建议签字**。

- `完备度通过` — 接受上表 GAP  
- `打回：G-…` — 指定要补的 GAP  
- `打回：AC-F-…` — 指定某条用例不认可
