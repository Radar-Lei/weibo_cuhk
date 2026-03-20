# 深圳广州地铁微博数据采集

## What This Is

基于 Scrapy 框架的微博搜索爬虫项目，用于采集深圳和广州地铁相关的微博数据。覆盖所有地铁线路名称、站点名称作为搜索关键词，综合收集地铁相关舆论数据供后续分析使用。

## Core Value

安全、完整地采集深圳和广州地铁相关微博数据，不触发微博账号封禁。

## Requirements

### Validated

- [x] 准备完整的关键词列表（深圳+广州所有地铁线路名称、站点名称） — Validated in Phase 1: 基础修复与关键词准备
- [x] Cookie 从 settings.py 迁移到 .env 文件，并确保 .env 在 .gitignore 中 — Validated in Phase 1: 基础修复与关键词准备

### Active
- [x] 保守防封策略：15-20秒延迟 + 随机抖动 + 请求头轮换 — Validated in Phase 2: 防封体系建设
- [x] 断点续爬：已完成的关键词+日期分片自动跳过 — Validated in Phase 3: 断点续爬与端到端验证
- [ ] 爬虫运行后自动监控，遇到问题自动修复
- [ ] 数据输出为 CSV 格式，按关键词分目录存储

### Out of Scope

- 数据库存储（MySQL/MongoDB）— 当前只用 CSV
- 图片/视频下载 — 只需文本数据
- 实时推送/告警 — 后续需要时再加
- 其他城市地铁数据 — 当前仅深圳和广州

## Context

- 项目基于 dataabc/weibo-search 开源项目，已有完整的搜索爬虫架构
- 搜索日期范围：2025-11-01 ~ 2026-01-31
- 已有微博 Cookie（需迁移到 .env）
- ~~settings.py 第24行有语法错误（中文逗号），需修复~~ — Fixed in Phase 1
- 爬虫支持递归细化搜索策略（按天→按小时→按地区→按城市）

## Constraints

- **账号安全**: 必须采用保守爬取策略，避免微博账号被封禁
- **Cookie 安全**: Cookie 不能提交到版本控制
- **运行环境**: Python 3.14.2，本地运行
- **数据范围**: 2025-11-01 至 2026-01-31

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| 使用外部关键词文件而非内嵌列表 | 关键词数量多（数百个站点），便于维护 | ✓ Phase 1 |
| 保守爬取策略 (15-20s + 抖动) | 用户明确要求账号安全优先 | ✓ Phase 2 |
| 断点续爬机制 | 关键词多、日期范围大，需支持中断恢复 | ✓ Phase 3 |

---
*Last updated: 2026-03-20 after Phase 3 completion (all v1 phases complete)*
