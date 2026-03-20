# Roadmap: 深圳广州地铁微博数据采集

## Overview

将一个有语法错误、无法启动的开源微博爬虫改造为可安全、可靠地采集深圳广州地铁舆情数据的生产工具。三个阶段：先让爬虫能跑起来（基础修复 + 关键词），再让它安全地跑（防封体系），最后让它跑得住（断点续爬 + 端到端验证）。

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [ ] **Phase 1: 基础修复与关键词准备** - 修复语法错误、安全管理 Cookie、准备完整关键词列表，使爬虫具备启动条件
- [ ] **Phase 2: 防封体系建设** - 建立 UA 轮换、随机延迟、封禁检测等防封机制，使爬虫可安全大规模运行
- [x] **Phase 3: 断点续爬与端到端验证** - 实现进度记录与恢复机制，完成端到端试爬验证 (completed 2026-03-20)

## Phase Details

### Phase 1: 基础修复与关键词准备
**Goal**: 爬虫能正常启动、Cookie 安全管理、拥有完整的搜索关键词输入
**Depends on**: Nothing (first phase)
**Requirements**: BASE-01, BASE-02, BASE-03, BASE-04, KW-01, KW-02, KW-03, KW-04, KW-05, KW-06
**Success Criteria** (what must be TRUE):
  1. 执行 `scrapy crawl search` 不再因语法错误而报错退出
  2. Cookie 从 .env 文件加载，settings.py 中不包含任何硬编码 Cookie
  3. .env 文件不会被 git 追踪（在 .gitignore 中）
  4. keyword_list.txt 包含深圳和广州所有地铁线路名称和站点名称，格式正确
  5. `pip install -r requirements.txt` 可安装所有必要依赖
**Plans**: 2 plans

Plans:
- [ ] 01-01-PLAN.md — 修复 settings.py（语法错误 + Cookie 迁移 + 依赖更新 + 测试）
- [ ] 01-02-PLAN.md — 创建完整关键词文件 keyword_list.txt + 测试

### Phase 2: 防封体系建设
**Goal**: 爬虫具备完整的反封禁能力，可以安全地进行大规模搜索
**Depends on**: Phase 1
**Requirements**: SAFE-01, SAFE-02, SAFE-03, SAFE-04, SAFE-05
**Success Criteria** (what must be TRUE):
  1. 请求间隔在 7.5-22.5 秒之间随机波动（15s base + 0.5x-1.5x 随机化）
  2. 每次请求使用随机 User-Agent，不再使用固定 UA
  3. 爬虫启动时自动检测 Cookie 有效性，Cookie 失效时给出明确提示而非静默空跑
  4. 遇到 403/429 或登录页重定向时，爬虫自动指数退避而非继续请求
**Plans**: 2 plans

Plans:
- [ ] 02-01-PLAN.md — 配置请求延迟随机化 + UA 轮换中间件 + 封禁检测退避中间件
- [ ] 02-02-PLAN.md — 移除 get_ip() 同步调用 + Cookie 启动验证

### Phase 3: 断点续爬与端到端验证
**Goal**: 爬虫支持中断恢复，并通过端到端试爬验证整个采集流程
**Depends on**: Phase 2
**Requirements**: RESUME-01, RESUME-02, RESUME-03, RUN-01, RUN-02
**Success Criteria** (what must be TRUE):
  1. 爬虫中断后重新启动，已完成的 (keyword, date) 分片被自动跳过
  2. 每完成一个分片，进度立即持久化到文件（断电不丢失已完成进度）
  3. 日志输出包含关键运行信息（当前关键词、日期分片、已完成数量）
  4. 执行 `scrapy crawl search` 可正常输出 CSV 数据文件
**Plans**: 2 plans

Plans:
- [ ] 03-01-PLAN.md — 实现 checkpoint 断点续爬机制 + INFO 日志级别 + 测试
- [ ] 03-02-PLAN.md — 端到端试爬验证（人工检查点）

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. 基础修复与关键词准备 | 0/2 | Planning complete | - |
| 2. 防封体系建设 | 0/2 | Planning complete | - |
| 3. 断点续爬与端到端验证 | 2/2 | Complete   | 2026-03-20 |
