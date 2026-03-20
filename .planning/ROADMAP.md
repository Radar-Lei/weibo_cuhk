# Roadmap: 深圳广州地铁微博数据采集

## Milestones

- ✅ **v1.0 MVP** — Phases 1-3 (shipped 2026-03-20) → [Archive](milestones/v1.0-ROADMAP.md)
- 🚧 **v1.2 结果分组输出** — Phase 4 (in progress)

## Phases

<details>
<summary>✅ v1.0 MVP (Phases 1-3) — SHIPPED 2026-03-20</summary>

- [x] Phase 1: 基础修复与关键词准备 (2/2 plans) — completed 2026-03-20
- [x] Phase 2: 防封体系建设 (2/2 plans) — completed 2026-03-20
- [x] Phase 3: 断点续爬与端到端验证 (2/2 plans) — completed 2026-03-20

</details>

- [ ] **Phase 4: 城市分组输出** - 按城市拆分关键词并将爬取结果按城市/月份分目录输出

## Phase Details

### Phase 4: 城市分组输出
**Goal**: 用户运行爬虫后，结果自动按城市和月份组织到独立目录和文件中
**Depends on**: Phase 3 (v1.0 已完成)
**Requirements**: OUTPUT-01, OUTPUT-02, OUTPUT-03
**Success Criteria** (what must be TRUE):
  1. 深圳和广州各有独立的关键词列表文件，爬虫能分别加载使用
  2. 爬取结果自动存入城市子目录（`results/shenzhen/`、`results/guangzhou/`），不再混在一起
  3. 每个城市目录内按月份生成独立 CSV 文件（如 `results/shenzhen/2025-11.csv`）
  4. 已有的断点续爬和防封机制不受影响，正常工作
**Plans**: 2 plans

Plans:
- [ ] 04-01-PLAN.md — 拆分关键词文件 + settings 配置 + Spider 多城市加载和 city 注入 + 三元组 checkpoint
- [ ] 04-02-PLAN.md — CsvPipeline 按城市+月份路由输出 + Pipeline 测试

## Progress

**Execution Order:**
Phase 4

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 1. 基础修复与关键词准备 | v1.0 | 2/2 | Complete | 2026-03-20 |
| 2. 防封体系建设 | v1.0 | 2/2 | Complete | 2026-03-20 |
| 3. 断点续爬与端到端验证 | v1.0 | 2/2 | Complete | 2026-03-20 |
| 4. 城市分组输出 | v1.2 | 0/2 | Not started | - |
