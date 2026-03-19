# Project Research Summary

**Project:** 深圳广州地铁微博数据采集 (Weibo Metro Data Scraper)
**Domain:** 大规模微博搜索爬虫（数百关键词 x 92天时间跨度）
**Researched:** 2026-03-20
**Confidence:** MEDIUM-HIGH

## Executive Summary

本项目基于开源项目 dataabc/weibo-search 构建一个微博搜索爬虫，用于采集深圳和广州地铁相关的舆情数据。该项目的核心挑战不在于爬虫技术本身（Scrapy 框架成熟可靠），而在于**大规模爬取场景下的生存能力**：300-500个关键词 x 92天日期范围 = 数万个搜索分片，以保守的15-20秒间隔计算，整个任务需要连续运行1-3周。在这个时间尺度上，Cookie过期、账号封禁、程序中断都是必然事件而非偶然风险。

研究发现当前代码存在多个阻塞性问题：settings.py 有语法错误（全角逗号）导致爬虫无法启动；Cookie 硬编码在源码中有泄露风险；无断点续爬机制；防封策略过于简单（固定10秒延迟，无UA轮换）。更关键的是，上游项目的核心反50页限制策略依赖地域参数递归细化，但**微博已于2025年移除了搜索的地域筛选功能**，这意味着热门关键词在高峰时段的数据会被静默截断。

推荐方案是：保持 Scrapy 框架不变，分四个阶段渐进改造。第一阶段修复基础设施（语法、Cookie安全、关键词文件）；第二阶段建立防封体系（随机延迟、TLS指纹伪装、封禁检测）；第三阶段实现断点续爬和数据完整性保障；第四阶段试爬验证后全面执行。技术栈精简：仅新增 python-dotenv（环境变量）和 scrapy-impersonate（TLS伪装），不引入代理池、数据库或浏览器自动化。

## Key Findings

### Recommended Stack

技术栈以最小侵入性为原则：保留现有 Scrapy 架构，仅添加必要的安全和防封组件。所有推荐库都有明确的 Python 3.14 兼容性（scrapy-impersonate 需实际验证）。

**Core technologies:**
- **Scrapy 2.14.2**: 爬虫框架 -- 项目已基于此框架，最新稳定版修复了安全漏洞
- **python-dotenv 1.2.2**: 环境变量管理 -- 将Cookie从源码迁移到.env，最轻量方案
- **scrapy-impersonate 1.6.3**: TLS指纹伪装 -- 微博检测TLS指纹，此库模拟真实浏览器签名
- **Scrapy AutoThrottle (内置)**: 自适应限速 -- 基于响应时间动态调整延迟

**明确排除的方案:** 代理IP池（单账号收益有限）、Selenium（搜索页服务端渲染无需JS）、Scrapy-Redis（单机足够）、fake-useragent（scrapy-impersonate已内置UA轮换）。

### Expected Features

**Must have (table stakes):**
- Cookie安全管理（.env迁移）-- 阻止凭证泄露
- settings.py语法修复（全角逗号）-- 爬虫当前无法启动
- 完整关键词列表文件（300-500个关键词）-- 核心数据输入
- 保守请求延迟（15-20s + 随机抖动）-- 账号存活前提
- 断点续爬（keyword+date分片级别）-- 数周任务必须可恢复
- Cookie有效性检测 -- 避免Cookie过期后空跑浪费请求
- 移除get_ip()同步调用 -- 消除请求量翻倍和封号风险

**Should have (competitive):**
- AutoThrottle自适应节流 -- 比固定延迟更智能
- 封禁检测与自动退避 -- 检测403/429后指数退避
- 进度报告与统计 -- 数万分片需要可见的进度
- 去重持久化 -- 重启后不产生重复数据
- 数据质量校验 -- 检测XPath失效导致的空值

**Defer (v2+):**
- 关键词分批调度 -- 断点续爬+保守延迟已足够
- 请求头完整模拟 -- UA轮换通常已足够
- 数据完整性报告生成 -- 可在采集完成后后处理

### Architecture Approach

架构保持 Scrapy 标准模式，通过新增中间件和Pipeline扩展功能。关键设计决策：Cookie从settings分离由AntiBanMiddleware注入；断点续爬使用双层机制（自定义checkpoint.json + Scrapy JOBDIR）；checkpoint粒度为(keyword, date)级别，在恢复效率和文件大小间取得平衡。

**Major components:**
1. **EnvConfigLoader (settings.py内)** -- 从.env加载Cookie等敏感配置
2. **AntiBanMiddleware (middlewares.py)** -- Cookie注入、UA轮换、随机延迟、封禁检测
3. **CheckpointPipeline (pipelines.py)** -- 记录已完成的keyword+date分片，支持断点恢复
4. **SearchSpider (spiders/search.py)** -- 重构start_requests()支持分片跳过，移除get_ip()
5. **KeywordFileLoader (utils/)** -- 从keywords.txt读取关键词列表

**关键模式：** 配置分层（.env > settings.py > Spider默认值）；Meta传递上下文；Signal驱动生命周期；checkpoint定期批量写入而非逐条。

### Critical Pitfalls

1. **地域参数已失效** -- 微博2025年移除搜索地域筛选，递归细化策略断裂，热门关键词高峰时段数据静默截断。需改用微博类型（原创/转发）拆分，并标记可能不完整的分片。
2. **固定延迟+单Cookie = 必然封号** -- 连续搜索约20次可能触发验证码。必须使用15-20秒随机延迟 + AutoThrottle + 封禁检测退避。
3. **无断点续爬 = 数据丢失** -- 1-3周运行周期内中断是必然事件。需要(keyword, date)粒度的checkpoint文件。
4. **Cookie硬编码泄露** -- settings.py中的Cookie已在Git历史中，必须立即迁移到.env并旋转Cookie。
5. **请求量爆炸** -- 保守估算11.5万+小时（5天+），实际含细化和翻页可能2-3倍。需分批执行并预留Cookie更新时间。

## Implications for Roadmap

### Phase 1: 基础设施修复与安全加固
**Rationale:** 当前代码有语法错误无法启动，Cookie在源码中泄露。这些是所有后续工作的前提。
**Delivers:** 可启动的爬虫、安全的配置管理、完整的关键词输入
**Addresses:** settings.py语法修复、Cookie .env迁移、.gitignore配置、关键词列表文件创建、requirements.txt更新
**Avoids:** 陷阱#4（Cookie泄露）、陷阱#5（语法错误）、陷阱#9（关键词设计需在此阶段定义分层策略）

### Phase 2: 防封体系建设
**Rationale:** 没有防封策略就不应该大规模爬取，否则账号会在数小时内被封。依赖Phase 1的.env Cookie。
**Delivers:** AntiBanMiddleware（UA轮换、随机延迟、Cookie注入、封禁检测）、AutoThrottle配置、get_ip()移除
**Uses:** scrapy-impersonate（TLS伪装）、Scrapy AutoThrottle（内置）
**Implements:** AntiBanMiddleware组件、settings.py防封配置
**Avoids:** 陷阱#2（固定延迟封号）、陷阱#6（get_ip同步请求）

### Phase 3: 断点续爬与数据可靠性
**Rationale:** 防封体系就绪后，需要确保长时间运行的任务可以安全中断和恢复。依赖Phase 1的关键词文件。
**Delivers:** CheckpointPipeline、start_requests()重构（分片跳过）、去重持久化、Cookie有效性检测
**Implements:** CheckpointPipeline组件、SearchSpider改造
**Avoids:** 陷阱#3（无断点续爬）、陷阱#12（去重集合丢失）

### Phase 4: 试爬验证与全面执行
**Rationale:** 所有机制就绪后，必须先小规模验证再全面展开。需要评估实际请求量和数据质量。
**Delivers:** 试爬报告、请求量估算、XPath选择器验证、数据完整性标记机制
**Addresses:** 搜索策略优化（应对50页限制和地域参数失效）、日志级别调整、数据质量校验
**Avoids:** 陷阱#1（地域参数失效）、陷阱#7（XPath失效）、陷阱#8（50页限制）、陷阱#10（请求量爆炸）

### Phase Ordering Rationale

- Phase 1 -> Phase 2: Cookie安全管理是防封中间件Cookie注入的前提
- Phase 1 -> Phase 3: 关键词文件是断点续爬（知道哪些关键词已完成）的前提
- Phase 2 -> Phase 4: 必须有防封策略才能安全试爬
- Phase 3 -> Phase 4: 必须有断点续爬才能应对试爬中的中断
- Phase 2 和 Phase 3 可以部分并行开发，但建议防封优先（更紧迫）

### Research Flags

Phases likely needing deeper research during planning:
- **Phase 2:** scrapy-impersonate 在 Python 3.14 下的兼容性需实际安装验证；单IP单Cookie场景下RandomBrowserMiddleware应固定一个浏览器类型而非随机切换
- **Phase 4:** 地域参数失效后的替代细化策略（按微博类型拆分）需要实际测试微博搜索API的当前行为

Phases with standard patterns (skip research-phase):
- **Phase 1:** 全部是标准操作（python-dotenv集成、文件读取、语法修复），文档充分
- **Phase 3:** Scrapy Pipeline/Signal 模式成熟，checkpoint设计已有详细方案

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Scrapy 2.14.2 官方文档确认兼容性；python-dotenv 是行业标准；唯一不确定项是 scrapy-impersonate 对 Python 3.14 的支持 |
| Features | HIGH | 基于上游项目Issue和代码审查，需求清晰，优先级明确 |
| Architecture | HIGH | 标准Scrapy模式扩展，组件边界清晰，已有详细设计方案和代码示例 |
| Pitfalls | MEDIUM-HIGH | 严重陷阱有多个来源交叉验证（GitHub Issues + 社区经验）；地域参数失效是关键发现；请求量估算基于推算需实际试爬验证 |

**Overall confidence:** MEDIUM-HIGH

### Gaps to Address

- **scrapy-impersonate Python 3.14 兼容性:** 需在开发环境实际 `pip install` 验证，如不兼容需回退到手动UA列表方案
- **微博搜索当前行为:** 地域参数失效后，需实际测试按微博类型（原创/转发）和排序方式拆分是否有效绕过50页限制
- **关键词列表完整性:** 需要收集深圳+广州所有地铁线路名和站点名（含编号和别名），预计300-500个，来源需确认
- **Cookie有效期:** 文献称24-48小时，但实际有效期因账号状态而异，需试爬中观察
- **实际请求量:** 保守估算5天+，但含递归细化后的真实请求量需要样本关键词试爬后才能确定

## Sources

### Primary (HIGH confidence)
- [Scrapy 2.14.2 Release Notes](https://docs.scrapy.org/en/latest/news.html) -- 版本兼容性和安全修复
- [Scrapy Jobs Documentation](https://docs.scrapy.org/en/latest/topics/jobs.html) -- JOBDIR断点续爬机制
- [scrapy-impersonate GitHub](https://github.com/jxlil/scrapy-impersonate) -- TLS指纹伪装库
- [dataabc/weibo-search GitHub](https://github.com/dataabc/weibo-search) -- 上游项目源码
- 项目代码审查 -- settings.py/search.py/pipelines.py 直接分析

### Secondary (MEDIUM confidence)
- [GitHub Issue #565 - 地域参数失效](https://github.com/dataabc/weibo-search/issues/565) -- 用户实测验证
- [GitHub Issue #45 - 50页限制](https://github.com/dataabc/weibo-search/issues/45) -- 搜索结果上限
- [GitHub Issue #226 - 被ban](https://github.com/dataabc/weibo-crawler/issues/226) -- 账号封禁案例
- [GitHub Issue #554 - 爬取数量突然减少](https://github.com/dataabc/weibo-search/issues/554) -- 封号前兆
- [腾讯云 - Cookies池搭建](https://cloud.tencent.com/developer/article/1151808) -- Cookie轮换策略

### Tertiary (LOW confidence)
- [微博爬虫防封经验 (CSDN)](https://blog.csdn.net/u012842255/article/details/69942569) -- 个人经验帖，需验证时效性
- 请求量估算 -- 基于关键词数量和延迟的数学推算，需试爬验证

---
*Research completed: 2026-03-20*
*Ready for roadmap: yes*
