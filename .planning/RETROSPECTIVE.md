# Project Retrospective

## Milestone: v1.0 — 深圳广州地铁微博数据采集 MVP

**Shipped:** 2026-03-20
**Phases:** 3 | **Plans:** 6

### What Was Built
- 修复 settings.py 语法错误，Cookie 迁移到 .env 安全管理
- 创建 700 个地铁搜索关键词（深圳+广州全部线路和站点）
- UA 轮换中间件 + 封禁检测指数退避中间件
- Cookie 启动验证，失效时自动停止
- 基于 checkpoint.json 的断点续爬机制（原子写入）
- 端到端试爬验证通过，29 个自动化测试

### What Worked
- 三个阶段均为纯基础设施，Smart Discuss 正确跳过了交互式讨论
- Wave 并行执行有效——每个阶段的两个 Plan 无文件冲突，并行完成
- TDD 模式在 Phase 3 中先写测试再实现，测试覆盖完整
- Phase 2 验证发现 fake-useragent 依赖遗漏，快速修复后通过

### What Was Inefficient
- Phase 3 的 03-02 Plan 设为人工检查点（autonomous: false），需要用户手动运行爬虫验证——这是不可避免的（需要有效 Cookie）
- 执行器将 END_DATE 改为测试值后未自动恢复，需要手动修复

### Patterns Established
- Scrapy 中间件模式：功能通过 DOWNLOADER_MIDDLEWARES 注册
- 进度文件使用 tempfile + os.replace 原子写入
- Cookie 验证在 start_requests 中作为第一个请求发出

### Key Lessons
- 纯基础设施阶段可以安全跳过 discuss，节省时间
- 依赖声明容易遗漏——验证器的 gap 检测很有价值
- 按天生成分片请求简化了断点续爬的实现

### Cost Observations
- Sessions: 1
- Timeline: ~1 day (2026-03-19 to 2026-03-20)
- Notable: 全部 3 个阶段在单次会话中完成

---

## Cross-Milestone Trends

| Milestone | Phases | Plans | Tests | Duration |
|-----------|--------|-------|-------|----------|
| v1.0      | 3      | 6     | 29    | 1 day    |
