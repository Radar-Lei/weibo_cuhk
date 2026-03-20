# Requirements: 深圳广州地铁微博数据采集

**Defined:** 2026-03-19
**Core Value:** 安全、完整地采集深圳和广州地铁相关微博数据，不触发微博账号封禁

## v1 Requirements

### 基础修复 (BASE)

- [x] **BASE-01**: 修复 settings.py 第24行全角逗号语法错误，使爬虫能正常启动
- [x] **BASE-02**: Cookie 从 settings.py 迁移到 .env 文件，通过 python-dotenv 加载
- [x] **BASE-03**: .env 文件已在 .gitignore 中（已满足），确认不会被提交到版本控制
- [x] **BASE-04**: 更新 requirements.txt，包含所有必要依赖（scrapy, python-dotenv, fake-useragent 等）

### 关键词 (KW)

- [x] **KW-01**: 创建 keyword_list.txt，包含深圳所有地铁线路名称（如"1号线""罗宝线"等）
- [x] **KW-02**: keyword_list.txt 包含深圳所有地铁站点名称
- [x] **KW-03**: keyword_list.txt 包含广州所有地铁线路名称
- [x] **KW-04**: keyword_list.txt 包含广州所有地铁站点名称
- [x] **KW-05**: 关键词格式为"站点名 地铁"或"线路名"，确保搜索结果相关性
- [x] **KW-06**: settings.py 中 KEYWORD_LIST 指向 keyword_list.txt 文件

### 防封策略 (SAFE)

- [x] **SAFE-01**: DOWNLOAD_DELAY 设为 15 秒，启用 RANDOMIZE_DOWNLOAD_DELAY（0.5x-1.5x 随机化）
- [x] **SAFE-02**: 实现 User-Agent 轮换中间件，每次请求随机选取浏览器 UA
- [x] **SAFE-03**: 移除 get_ip() 同步请求调用，IP 字段留空（减少请求量和封禁风险）
- [x] **SAFE-04**: 爬虫启动前验证 Cookie 有效性，失效时提示用户更新
- [x] **SAFE-05**: 检测 HTTP 403/429 或重定向到登录页等封禁信号，触发自动退避（指数退避：30s→60s→120s→暂停）

### 断点续爬 (RESUME)

- [x] **RESUME-01**: 实现基于文件的进度记录，记录已完成的 (keyword, date) 组合
- [x] **RESUME-02**: 爬虫启动时自动加载进度文件，跳过已完成的分片
- [x] **RESUME-03**: 每完成一个 (keyword, date) 分片后立即持久化进度

### 运行监控 (RUN)

- [x] **RUN-01**: 日志级别从 ERROR 提升到 INFO，记录关键运行信息
- [x] **RUN-02**: 爬虫可通过 `scrapy crawl search` 正常启动并输出 CSV 数据

## v2 Requirements

### 增强功能

- **ENH-01**: AutoThrottle 自适应节流（根据服务器响应时间动态调整延迟）
- **ENH-02**: 去重持久化（文件或 SQLite 保存已处理微博 ID，跨重启保持）
- **ENH-03**: 进度报告与统计（已完成关键词数、预计剩余时间、成功/失败计数）
- **ENH-04**: 数据质量校验（检测解析字段合理性，异常数据记日志）
- **ENH-05**: 请求头完整模拟（补全 Referer、Sec-Fetch-* 等头部）
- **ENH-06**: 关键词分批调度（每批之间插入 5-10 分钟间隔）

## Out of Scope

| Feature | Reason |
|---------|--------|
| 代理 IP 池 | 单账号场景，保守延迟策略已足够 |
| Cookie 池/多账号轮换 | 需多个账号，维护成本高 |
| 数据库存储（MySQL/MongoDB） | CSV 对当前分析需求足够 |
| 图片/视频下载 | 只需文本数据，媒体下载增加封禁风险 |
| 分布式爬虫 | 单机足够，过度工程 |
| Selenium/浏览器自动化 | Scrapy + XPath 解析已可用 |
| 其他城市地铁数据 | 当前仅深圳和广州 |
| 实时推送/告警 | 后续需要时再加 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| BASE-01 | Phase 1 | Complete |
| BASE-02 | Phase 1 | Complete |
| BASE-03 | Phase 1 | Complete |
| BASE-04 | Phase 1 | Complete |
| KW-01 | Phase 1 | Complete |
| KW-02 | Phase 1 | Complete |
| KW-03 | Phase 1 | Complete |
| KW-04 | Phase 1 | Complete |
| KW-05 | Phase 1 | Complete |
| KW-06 | Phase 1 | Complete |
| SAFE-01 | Phase 2 | Complete |
| SAFE-02 | Phase 2 | Complete |
| SAFE-03 | Phase 2 | Complete |
| SAFE-04 | Phase 2 | Complete |
| SAFE-05 | Phase 2 | Complete |
| RESUME-01 | Phase 3 | Complete |
| RESUME-02 | Phase 3 | Complete |
| RESUME-03 | Phase 3 | Complete |
| RUN-01 | Phase 3 | Complete |
| RUN-02 | Phase 3 | Complete |

**Coverage:**
- v1 requirements: 20 total
- Mapped to phases: 20
- Unmapped: 0 ✓

---
*Requirements defined: 2026-03-19*
*Last updated: 2026-03-20 after roadmap creation*
