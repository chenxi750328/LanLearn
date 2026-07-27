# IPD 测试 Skill 双轴完备度改动说明（通知 WSL AG 合入）

**日期：** 2026-07-27  
**作者会话：** LanLearn / Cursor Agent（Windows）  
**状态：** Windows + WSL 用户目录技能**已写入**；vcompany 交付件模版**已改**；请 WSL 侧 AG **确认/合入记忆与流程引用**，勿与 LanLearn 仓库内 `.cursor/openspec-*` 混淆。

---

## 0. 先分清两件事（避免合错）

| # | 改动 | 位置 | 要不要进 LanLearn PR |
|---|------|------|----------------------|
| **A. IPD 测试完备度双轴（本文主题）** | `vc-test-*-author/review` + `dfx-axis.md` + 交付件模版 | **用户级** `~/.cursor/skills/`（Win+WSL）+ **vcompany** `docs/templates/` | **否**（不在 LanLearn 业务仓） |
| **B. OpenSpec opsx 命令** | `.cursor/commands/opsx-*`、`.cursor/skills/openspec-*` | **LanLearn 仓库**本地 commit `4aa66e5`（尚未成功 push） | 仅当你们决定把 OpenSpec 工具链纳入该仓；**与 A 无关** |

WSL AG 合入请只处理 **A**。

---

## 1. 为何改

人审完备度时发现：

1. OR / FT / SR / AR 被误当成「四个质量维度」→ 实际是**功能 SPEC 分层**，不正交。  
2. 缺 **DFX**（可靠/可用/性能/安全/扩展/兼容/可服务/可观测）轴 → 无法评估「质量属性测全了没」。  
3. gstack `/ship` coverage 主要是**代码路径 + 用户流**，**不是** DFX 全表；不能单独当 IPD 完备度工具。

因此把 IPD 测试方案/用例/评审 Skill 改成强制 **双轴**：

- **轴 F：** OR/FT/SR/AR（功能追溯）  
- **轴 Q：** Q-REL / Q-AVL / Q-PERF / Q-SEC / Q-SCA / Q-CMP / Q-SVC / Q-OBS  

规则：设计**已承诺**的 DFX 必须有 TC 或 BLOCK；**未承诺**必须显式 BLOCK 列表，禁止「没写 = 已覆盖」。

---

## 2. 改了哪些文件

### 2.1 Cursor Skills（用户目录，非 git 仓内默认）

三套 Skill **均已改**，并新增共用 `dfx-axis.md`：

| Skill | 角色 |
|-------|------|
| `vc-test-plan-author` | 写测试方案 |
| `vc-test-case-author` | 写测试用例 |
| `vc-test-deliverable-review` | 评方案/用例 |

**Windows 路径：**

```text
C:\Users\chenx\.cursor\skills\vc-test-plan-author\
  SKILL.md, reference.md, dfx-axis.md, dispatch.md
C:\Users\chenx\.cursor\skills\vc-test-case-author\
  SKILL.md, reference.md, dfx-axis.md, dispatch.md
C:\Users\chenx\.cursor\skills\vc-test-deliverable-review\
  SKILL.md, checklist.md, dfx-axis.md, dispatch.md
```

**WSL 路径（Ubuntu-22.04，已于 2026-07-27 从 Windows 同步过）：**

```text
/home/cx/.cursor/skills/vc-test-plan-author/
/home/cx/.cursor/skills/vc-test-case-author/
/home/cx/.cursor/skills/vc-test-deliverable-review/
```

每个目录均应含 **`dfx-axis.md`**。若某 AG 家目录不是 `cx`，请对照拷贝到该用户 `~/.cursor/skills/`。

### 2.2 vcompany 交付件模版（WSL 真源）

```text
/home/cx/vcompany/docs/templates/交付件_测试方案.md
  + §3.4 DFX 表；§4 策略加「DFX（轴 Q）」行
  模版版本：2026-07-27（+§3.4 DFX 双轴）

/home/cx/vcompany/docs/templates/交付件_测试用例.md
  + 字段「轴」「DFX-ID」；追溯矩阵加列
  模版版本：2026-07-27（+轴/DFX-ID）
```

若 vcompany 有 git：请 WSL AG **自行 commit/合入**模版（本会话改的是磁盘文件，未必已进你们远程）。

---

## 3. 改成什么样（摘要）

### 3.1 `dfx-axis.md`（三 Skill 共用）

- 定义轴 F / 轴 Q 公式与 Q-* 表  
- 评审输出必须分 `#### 轴 F` / `#### 轴 Q`  
- 一票否决 V-Q1 / V-Q2 / V-Q3  
- 标明与 gstack `/ship` `/benchmark` `/cso` 的边界  

### 3.2 `vc-test-plan-author`

- 流程增加：填 §3.4 DFX 承诺/未承诺表  
- CHECKLIST 增加 `TST-DFX-01`  
- 目标 ID 增加 `{MOD}-DFX-001`  
- Q-TST-001 PASS 条件：**轴 F 与轴 Q 均 ≥100%**  

### 3.3 `vc-test-case-author`

- 覆盖铁律拆成轴 F / 轴 Q  
- TC 必填：`轴`、`DFX-ID`  
- 类型扩展：可靠降级 / 兼容 / 可服务 等  
- 禁止：用功能覆盖率冒充 DFX 已测  

### 3.4 `vc-test-deliverable-review`

- 角色分工明确查轴 Q  
- 评审步骤先 F 后 Q  
- 输出格式强制分轴  
- checklist：TP-04b、TC-13/14、V-Q*  

---

## 4. WSL AG 合入检查清单

```text
- [ ] 1. ls ~/.cursor/skills/vc-test-*/dfx-axis.md   # 三份都在
- [ ] 2. rg "轴 Q|DFX-ID|TST-DFX-01|V-Q1" ~/.cursor/skills/vc-test-plan-author/SKILL.md
- [ ] 3. rg "### 3.4 DFX" ~/vcompany/docs/templates/交付件_测试方案.md
- [ ] 4. rg "DFX-ID" ~/vcompany/docs/templates/交付件_测试用例.md
- [ ] 5. （若 vcompany 是 git）commit 模版并推远程 / 开 PR
- [ ] 6. 通知陈正齐/陈正孤：新方案/用例必须带 §3.4 与轴列；旧 V2 不强制回溯，新 REV 起生效
- [ ] 7. 不要把 LanLearn 的 .cursor/openspec-* 误当成本次 IPD Skill 合入对象
```

**若 WSL 技能目录过期**，从 Windows 再同步：

```bash
# 在 WSL 执行（按实际 Windows 用户名调整）
WIN=/mnt/c/Users/chenx/.cursor/skills
for s in vc-test-plan-author vc-test-case-author vc-test-deliverable-review; do
  mkdir -p "$HOME/.cursor/skills/$s"
  cp -v "$WIN/$s/SKILL.md" "$WIN/$s/dfx-axis.md" "$HOME/.cursor/skills/$s/"
  [ -f "$WIN/$s/reference.md" ] && cp -v "$WIN/$s/reference.md" "$HOME/.cursor/skills/$s/"
  [ -f "$WIN/$s/checklist.md" ] && cp -v "$WIN/$s/checklist.md" "$HOME/.cursor/skills/$s/"
done
```

---

## 5. 生效范围建议

| 范围 | 建议 |
|------|------|
| 新写的测试方案/用例 | **必须**双轴 |
| 已 archive 的 M0 V2 | 不强制重写；下一次 REV/增量补 §3.4 |
| LanLearn 产品验收 | 已按双轴矩阵做人审（与 IPD Skill 同构，独立仓） |

---

## 6. 联系 / 真源

- 技能正文真源（本机）：Win + WSL `~/.cursor/skills/vc-test-*`  
- 模版真源：`/home/cx/vcompany/docs/templates/交付件_测试*.md`  
- 本文副本（LanLearn 文档，便于转发）：  
  `docs/superpowers/qa/2026-07-27-ipd-test-skills-dfx-dual-axis.md`
