# LanLearn MVP — 验收完备度（功能 × DFX）

> **人评什么：** 轴 F / 轴 Q 的覆盖率与缺口是否可接受。  
> **人不评：** 用例正文、e2e/pytest 代码、自创「怪维度」混表。  
> **签字：** `完备度通过` 或 `打回：F-SR` / `打回：Q-REL` / `打回：G-…`

**正交约定**

| 轴 | 回答的问题 | 不是 |
|----|------------|------|
| **F 功能** | SPEC 分层（OR/FT/SR/AR）有没有对应测？ | 不是性能/安全等质量属性 |
| **Q DFX** | 设计**已承诺**的质量属性有没有测或显式 BLOCK？ | 不是再拆一遍功能场景 |

未在设计/计划承诺的 DFX → **BLOCK（算覆盖）**，禁止假装「没写就不算漏」。

---

## 0. 总览

| 项 | 值 |
|----|-----|
| 功能轴 F | **PASS**（承诺功能均有证据或 BLOCK） |
| DFX 轴 Q | **PASS-with-BLOCK**（承诺项：可靠/本机可用/可服务；其余 BLOCK） |
| 代理结论 | **PASS-with-BLOCK** |
| 一票否决 | 无（见 §V） |

---

## 轴 F — 功能追溯（OR / FT / SR / AR）

> 对应 OpenSpec / 设计成功标准 / 稳定 API。四层是**同一功能空间的粒度**，不要当成四个无关「质量维度」。

| ID | 层 | 分母怎么定 | N | M | % | 缺口 | 裁定 |
|----|----|------------|---|---|---|------|------|
| F-OR | OR 验收 | 设计 §9 成功标准 5 条 | 5 | 5 | 100% | 发音「独立验收」→ 见 Q/B-SPEECH BLOCK | PASS |
| F-FT | FT 特性 | OpenSpec `learning`+`architecture` 需求/场景 | 13 | 13 | 100% | 无 | PASS |
| F-SR | SR 接口 | 设计 §3.3 稳定 API（含 confirm）正向+关键失败 | 10+4 | 14 | 100% | 无 | PASS |
| F-AR | AR 模块 | 解析/组卷/Schema/计划切片等单元职责 | ≥8 | 8+ | 100% | 以 pytest 模块测为证 | PASS |

### F-OR 展开

| # | 成功标准 | 证据 | 状态 |
|---|----------|------|------|
| 1 | 托福计划 + 每日任务 | plans 测 + UI 建计划 | PASS |
| 2 | 文件/图片导入确认入库 | ingest 测 + e2e CSV/OCR | PASS |
| 3 | 背词 + ≥2 题型模考出报告 | study/exam 测 + UI | PASS |
| 4 | 无 Ollama 主路径可用；发音可独立验收 | 主路径 e2e + speech 503；**独立发音 = BLOCK** | PASS+BLOCK |
| 5 | OpenSpec 且 foundation 先落地 | archive 完成 | PASS |

### 功能侧浅覆盖 GAP（不挡主闭环，可打回）

| GAP-ID | 缺什么 | 建议 |
|--------|--------|------|
| G-L3-FLASH | L3 未走 flashcard（AR/单元有） | 接受或补 1 条 e2e |
| G-L3-TXT | L3 仅 CSV（TXT 单元有） | 接受或补 1 条 e2e |

---

## 轴 Q — DFX（仅「设计已承诺」进分母）

| ID | DFX | 设计承诺？ | 分母条目 | N | M | % | 证据或 BLOCK 理由 | 裁定 |
|----|-----|------------|----------|---|---|---|-------------------|------|
| Q-REL | 可靠性 / 降级 | **是**（§2.1#3、§5.5） | Ollama 宕主路径；OCR 失败不白屏；speech 503 | 3 | 3 | 100% | e2e S-10/S-11；API 503 | PASS |
| Q-AVL | 可用性（本机） | **是**（本机 Web 闭环） | 起服；`/ui` 可开；`/`→`/ui` | 3 | 3 | 100% | start + Playwright | PASS |
| Q-SVC | 可服务性 | **部分**（§6 错误体、`/docs`） | 统一错误字段；OpenAPI 可开 | 2 | 2 | 100% | `/docs` e2e；错误 code 单测/API | PASS |
| Q-SEC | 安全 | **否**（单用户本机、无账号） | — | 0 | 0 | — | **BLOCK**：本版无鉴权/多租户威胁模型 | BLOCK |
| Q-PERF | 性能 | **否** | — | 0 | 0 | — | **BLOCK**：无 SLO；不跑 `/benchmark` 门禁 | BLOCK |
| Q-SCA | 扩展性 | **架构有、测无承诺** | — | 0 | 0 | — | **BLOCK**：模块化/Adapter 是设计约束，无负载/水平扩展测 | BLOCK |
| Q-CMP | 兼容性 | **部分** | Windows Web UI | 1 | 1 | 100% | Playwright Chromium；华为客户端 **BLOCK**（并行提案） | PASS+BLOCK |
| Q-OBS | 可观测性 | **弱/未单列** | — | 0 | 0 | — | **BLOCK**：无指标/告警承诺 | BLOCK |

**轴 Q 公式：**  
`承诺 DFX 覆盖率 = 有 TC 或显式 BLOCK 的承诺项 / 设计已承诺项`  
未承诺项必须出现在 BLOCK 表，避免「没写 = 已覆盖」假绿。

### 显式 BLOCK 总表（功能非目标 + 未承诺 DFX）

| BLOCK-ID | 轴 | 内容 | 挡 MVP？ |
|----------|----|------|----------|
| B-SPEECH | F/Q | 真机发音评测 | 否 |
| B-HUAWEI | F/Q-CMP | 华为客户端 | 否 |
| B-SRS / B-CRAWL / B-CLOUD | F | 设计非目标 | 否 |
| B-SEC / B-PERF / B-SCA / B-OBS | Q | 未承诺 DFX | 否 |

---

## §V 一票否决（人可扫）

| V# | 条件 | 本仓 |
|----|------|------|
| V-F1 | 轴 F 某层承诺行无 TC 且无 BLOCK | 无 |
| V-Q1 | 设计已承诺 DFX 无 TC 且无 BLOCK | 无 |
| V-Q2 | 用「功能用例很多」冒充 DFX 已测 | 无（分轴列出） |
| V-X1 | 假绿（skip 当 PASS、文件存在冒充 HTTP） | 无 |

---

## 人审 30 秒

1. 轴 F 是否有空行？  
2. 轴 Q：**承诺行**是否都有 PASS 或 BLOCK？未承诺是否都在 BLOCK 表？  
3. GAP 接不接受？  
4. 回复一句即可。

**证据指针（代理维护）：** pytest 34 · Playwright 5 · `docs/superpowers/qa/*` · OpenSpec archive  
**可选冒烟：** [`acceptance-one-pager.md`](./acceptance-one-pager.md)（不用于评完备度）
