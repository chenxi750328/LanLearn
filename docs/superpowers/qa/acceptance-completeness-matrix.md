# LanLearn MVP — 用例完备度评审表（给人看）

> **你评什么：** 下表各维度的「覆盖率 + 缺口」是否可接受。  
> **你不评什么：** 用例正文、Playwright/pytest 代码、§D 十二条原文。  
> **签字句：** `完备度通过` / `打回：维度 {ID}`（例如 `打回：D-API`）。

**公式（与 VC `vc-test-deliverable-review` 同构）：**  
`覆盖率 = 已绑定证据的条目 M / 分母 N`；缺口须标 **GAP**（应补）或 **BLOCK**（本版不做，须写原因）。

**证据档（代理维护，人不必打开）：** pytest 34 · Playwright 5 · OpenSpec `learning`+`architecture` · 设计 §9

---

## 0. 总览（先看这一格）

| 项 | 值 |
|----|-----|
| 评审对象 | 托福 MVP（设计已批准 2026-07-27） |
| 代理完备度结论 | **PASS-with-BLOCK**（非目标已 BLOCK；有 2 项 L3 浅覆盖 GAP，不挡主闭环） |
| 一票否决（见 §V） | 无触发 |
| 请你裁定 | 接受 BLOCK/GAP → 回「完备度通过」；否则打回维度 ID |

---

## 1. 多维完备度（主表）

| ID | 维度 | 分母 N 怎么定 | N | M | 覆盖率 | 缺口摘要 | 代理裁定 |
|----|------|---------------|---|---|--------|----------|----------|
| D-OR | 成功标准追溯 | 设计 §9 共 5 条 | 5 | 5 | 100% | 无 | PASS |
| D-SPEC | OpenSpec 场景 | `architecture`+`learning` 场景合计 | 13 | 13 | 100% | 无（契约/单元/集成有绑定） | PASS |
| D-API | 稳定 API 正向 | 设计 §3.3 端点（含 confirm） | 10 | 10 | 100% | 无 | PASS |
| D-API-F | API 失败/降级 | 空库开计划、speech 503、OCR 降级、解析部分成功 | 4 | 4 | 100% | 「空库直接开考」仅单元/服务层，无独立浏览器条 → 归入 D-DEPTH 浅覆盖 | PASS |
| D-PATH | 路径类型 | 正常 / 失败 / 降级 / 边界 | 4 | 4 | 100% | 边界：不完整词条标 incomplete、无例句跳过 contextual | PASS |
| D-DEPTH | 测试深度 | 单元 · 合约/集成 · 浏览器 L3 · 真机 Ollama | 4 | 3 | 75% | **BLOCK**：真机发音（并行特性未开）；**GAP**：L3 未单独点 flashcard / TXT | PASS-with-GAP |
| D-EXAM | 题型完备 | 设计要求 ≥2 种托福词汇题型 | 2 | 2 | 100% | synonym_mcq + contextual_blank（单元+组卷）；UI 只验「能考出分」不拆题型 | PASS |
| D-SCHEMA | 词条五字段 | word/phonetic/audio/definitions/examples | 5 | 5 | 100% | Schema+seed/incomplete 有测 | PASS |
| D-OUT | 非目标显式 BLOCK | 设计 §1.5 / §10 + 计划 §H | 6 | 6 | 100% | 见 §3 BLOCK 表（算覆盖） | PASS |
| D-GATE | 质量门禁可复跑 | A9 pytest · A10 Playwright · `/qa` 报告 | 3 | 3 | 100% | 证据在 `docs/superpowers/qa/*` | PASS |

**加权说明：** D-OR / D-API / D-OUT / D-GATE 为人审 P0；D-DEPTH 的 GAP 不挡「主路径可用」，除非你要求 L3 全模式覆盖。

---

## 2. D-OR 展开（设计 §9 → 证据一行）

| # | 成功标准（分母） | 证据层 | 证据指针 | 状态 |
|---|------------------|--------|----------|------|
| 1 | 建托福计划 + 每日任务 | L2+L3 | `test_plans` · Playwright 建计划 | PASS |
| 2 | 文件+图片导入并确认入库 | L2+L3 | `test_ingest_*` · S-09/S-10 | PASS |
| 3 | 背词 + ≥2 题型模考出报告 | L1+L2+L3 | `test_study`/`test_exam` · UI 背词/模考 | PASS |
| 4 | 关 Ollama 主路径可用；发音可独立验收 | L2+L3 / BLOCK | speech 503 + 主路径 e2e；**发音独立验收 = BLOCK（未做 pronunciation）** | PASS+BLOCK |
| 5 | OpenSpec 管理且 foundation 先落地 | 文档 | archive `arch-foundation` → `toefl-vertical-slice` | PASS |

---

## 3. 显式 BLOCK（算覆盖，不算漏测）

| BLOCK-ID | 范围 | 原因 | 是否挡 MVP 验收 |
|----------|------|------|-----------------|
| B-SPEECH | 真机 Ollama 发音打分 | 并行特性，本切片 stub 503 | 否 |
| B-HUAWEI | 华为客户端 | 另提案 | 否 |
| B-SRS | 间隔复习 | 设计非目标 | 否 |
| B-CRAWL | 网页爬词 | 设计非目标 | 否 |
| B-CLOUD | 云同步/托管部署 | 计划 §H | 否 |
| B-LAND | `/land-and-deploy` | 无云管线对象 | 否 |

---

## 4. GAP 清单（你可打回的点）

| GAP-ID | 维度 | 缺什么 | 风险 | 代理建议 |
|--------|------|--------|------|----------|
| G-L3-FLASH | D-DEPTH | 浏览器未走 flashcard，仅 MCQ | 低（单元已覆盖） | 接受 / 或补 1 条 e2e |
| G-L3-TXT | D-DEPTH | 浏览器仅 CSV，TXT 仅单元 | 低 | 接受 / 或补 1 条 e2e |
| G-L3-EMPTY-EXAM | D-API-F | 空库开考的 4xx 无独立 UI 条 | 低（服务层有） | 接受 |

---

## 5. 一票否决自检（VC V1–V10 适配本仓）

| V# | 检查 | 结果 |
|----|------|------|
| V1 | 只有 curl/探活冒充方案 | 否 — 有 pytest+e2e+矩阵 |
| V2 | 条数远低于分母且无 BLOCK | 否 |
| V3 | 设计 §9 某行无证据 | 否 |
| V4 | 稳定 API 无失败/降级证据 | 否（空库/503/OCR） |
| V5 | 「文件存在」冒充 HTTP/UI | 否 |
| V6 | skip/假绿当 PASS | 否（本回合 collect 34） |
| V7 | 报告红但清单绿 | 否 |
| V8 | OpenSpec 与实现矛盾 | 未发现 |
| V9 | skip DEBT 写进预期 PASS | 否 |
| V10 | 双真源未 supersede | 归档后主规格单一 |

---

## 6. 人审动作（30 秒）

1. 看 §0 总览结论是否认同。  
2. 扫 §1：有无「覆盖率 <100% 且未写 BLOCK/GAP」。  
3. 看 §4 GAP：接受则过；不接受则 `打回：G-L3-FLASH` 这类 ID。  
4. **不要**打开 `e2e/system.spec.ts` 或 pytest 日志来评完备度。

---

## 7. 工具说明（回答「工具里有没有」）

| 工具/技能 | 能做什么 | 本仓用法 |
|-----------|----------|----------|
| **`vc-test-deliverable-review`** | 多维完备度 M/N、一票否决、假 PASS 审计 | **本表即其 LanLearn 适配产出**（无 vcompany 三轨 Subagent 时由代理填表） |
| **`vc-test-plan-author` / `vc-test-case-author`** | 写方案/用例 + 强制 COV 公式 | MVP 已实现后，用矩阵代替长用例正文给人审 |
| **gstack `/qa`** | 浏览器路径打勾 + Completeness 选项分 | 补 D-GATE / 路径证据，**不替代**本矩阵的分母追溯 |
| **本文件** | 人审唯一完备度入口 | H-AC-1 主件；一页纸场景改为可选冒烟 |

代理再跑验收时：**先刷新本表 M/N 与 GAP**，再更新执行摘要勾选。
