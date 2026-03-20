# 深圳广州地铁微博数据采集

## What This Is

基于 Scrapy 框架的微博搜索爬虫，用于采集深圳和广州地铁相关的微博数据。覆盖所有地铁线路名称、站点名称（700+ 关键词）作为搜索关键词，具备防封禁能力和断点续爬功能。

## Core Value

安全、完整地采集深圳和广州地铁相关微博数据，不触发微博账号封禁。

## Current Milestone: v1.2 结果分组输出

**Goal:** 按城市和月份分目录组织爬取结果，方便后续按城市、按时间段分析数据。

**Target features:**
- 按城市（深圳/广州）分目录输出 CSV
- 每个城市内按月份分文件（如 results/shenzhen/2025-11.csv）

## Current State

**v1.2 已交付** (2026-03-20)
- Phase 4 complete: 城市分组输出
- 深圳/广州独立关键词文件 (375 + 325 = 700 关键词)
- CsvPipeline 按城市+月份路由: `results/{city}/{YYYY-MM}.csv`
- 三元组 checkpoint (city, keyword, date)
- 41 个测试通过

**v1.0 已交付** (2026-03-20)
- 2,363 LOC Python，29 个测试通过
- 700 个地铁关键词（深圳16条线路+350站，广州19条线路+317站）
- 防封体系：15s 延迟随机化 + UA 轮换 + 封禁检测指数退避
- 断点续爬：基于 checkpoint.json 的分片级进度恢复
- 端到端试爬验证通过

## Requirements

### Validated

- ✓ 准备完整的关键词列表（深圳+广州所有地铁线路名称、站点名称） — v1.0
- ✓ Cookie 从 settings.py 迁移到 .env 文件，并确保 .env 在 .gitignore 中 — v1.0
- ✓ 保守防封策略：15-20秒延迟 + 随机抖动 + 请求头轮换 — v1.0
- ✓ 断点续爬：已完成的关键词+日期分片自动跳过 — v1.0
- ✓ 按城市（深圳/广州）分目录输出爬取结果 — v1.2 Phase 4
- ✓ 每个城市内按月份分文件（results/shenzhen/2025-11.csv） — v1.2 Phase 4

### Active

(No active requirements — v1.2 complete)

### Backlog

- [ ] 爬虫运行后自动监控，遇到问题自动修复

### Out of Scope

- 数据库存储（MySQL/MongoDB）— 当前只用 CSV
- 图片/视频下载 — 只需文本数据
- 实时推送/告警 — 后续需要时再加
- 其他城市地铁数据 — 当前仅深圳和广州

## Context

- 项目基于 dataabc/weibo-search 开源项目
- 搜索日期范围：2025-11-01 ~ 2026-01-31
- Cookie 通过 .env 文件管理，启动时自动验证有效性
- 爬虫支持递归细化搜索策略（按天→按小时→按地区→按城市）
- 技术栈：Scrapy 2.12+, python-dotenv, fake-useragent, pytest

## Constraints

- **账号安全**: 必须采用保守爬取策略，避免微博账号被封禁
- **Cookie 安全**: Cookie 不能提交到版本控制
- **运行环境**: Python 3.14.2，本地运行
- **数据范围**: 2025-11-01 至 2026-01-31

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| 使用外部关键词文件而非内嵌列表 | 关键词数量多（700+站点），便于维护 | ✓ v1.0 — keyword_list.txt |
| 保守爬取策略 (15s + 0.5x-1.5x 抖动) | 用户明确要求账号安全优先 | ✓ v1.0 — DOWNLOAD_DELAY=15 |
| 断点续爬用 JSON 文件而非 Scrapy JOBDIR | JOBDIR 基于 request fingerprint，无法按语义分片跳过 | ✓ v1.0 — checkpoint.json |
| 移除 get_ip() 同步调用 | 减少请求量和封禁风险 | ✓ v1.0 — IP 字段留空 |
| Cookie 验证在 start_requests 中执行 | 避免静默空跑，快速发现失效 Cookie | ✓ v1.0 |
| 按城市拆分关键词文件 + CITY_KEYWORDS 配置 | 城市归属明确，关键词维护独立 | ✓ v1.2 — keywords_shenzhen.txt / keywords_guangzhou.txt |
| CsvPipeline 按 city+month 路由 | 方便按城市、按时间段分析数据 | ✓ v1.2 — results/{city}/{YYYY-MM}.csv |

---
*Last updated: 2026-03-20 after v1.2 Phase 4 complete*
