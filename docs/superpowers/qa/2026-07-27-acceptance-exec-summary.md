# 一页纸验收 — 执行摘要（给 H-AC-2）

**一页纸：** `acceptance-one-pager.md`  
**执行时间：** 2026-07-27（plan refresh 同回合）

| # | 场景 | 结果 | 证据 |
|---|------|------|------|
| 1 | 打开学习页 | ✅ | Playwright S-02；`:8000/ui/` 200 |
| 2 | 建计划 | ✅ | Playwright S-05 |
| 3 | 背词 | ✅ | Playwright S-05 |
| 4 | 模考 | ✅ | Playwright S-05 |
| 5 | 进度 | ✅ | Playwright S-05 |
| 6 | CSV 导入 | ✅ | Playwright S-09 |
| 7 | OCR 降级 | ✅ | Playwright S-10 |
| 8 | 发音未开 | ✅ | Playwright S-11 speech 503 |

**自动化：** pytest 34 passed；Playwright 5 passed（2026-07-27 re-exec）。

**请你（产品负责人）只需回复：**  
- 「验收通过」→ H-AC-2 关闭  
- 或「打回：第 N 条」→ 代理修后再填本表
