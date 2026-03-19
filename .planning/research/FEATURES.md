# Feature Landscape

**Domain:** 微博搜索爬虫 -- 深圳广州地铁舆情数据采集
**Researched:** 2026-03-19

## Table Stakes

不实现则爬虫无法稳定运行或数据不可用。

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Cookie 安全管理（.env） | Cookie 硬编码在 settings.py 中，一旦提交到 Git 则账号泄露；当前第14行直接暴露会话令牌 | Low | 使用 python-dotenv，从 .env 加载，确保 .gitignore 包含 .env |
| settings.py 语法修复 | 第24行全角逗号导致配置加载失败，爬虫根本无法启动 | Low | 将 `}，` 改为 `},` |
| 完整关键词列表文件 | 数百个站点名称不可能内嵌代码，需要外部 txt 文件管理；当前只有 `['深圳 地铁']` 一个占位关键词 | Medium | 需收集深圳+广州所有线路名（含编号如"1号线""罗宝线"）和站点名称，预计 300-500 个关键词 |
| 保守请求延迟（15-20s + 随机抖动） | 当前 DOWNLOAD_DELAY=10 对于大规模爬取不够保守；用户明确要求账号安全优先于速度 | Low | 设置 DOWNLOAD_DELAY=15，启用 RANDOMIZE_DOWNLOAD_DELAY=True（Scrapy 内置，在 0.5x-1.5x 范围随机化） |
| User-Agent 轮换 | 当前只有单一固定 UA，极易被识别为爬虫；微博会检查 UA 一致性 | Medium | 使用 fake_useragent 库 + 自定义 Downloader Middleware，每次请求随机选取 Chrome/Firefox/Safari 的 UA |
| 断点续爬 | 300-500 个关键词 x 92 天日期范围 = 数万个搜索分片，不可能一次跑完；中断后从头开始浪费大量时间和请求配额 | High | 两层机制：(1) Scrapy JOBDIR 保存请求队列状态，(2) 基于文件的进度记录（已完成的 keyword+date 组合写入 CSV/JSON），启动时自动跳过 |
| Cookie 有效性检测 | Cookie 平均 24-48 小时过期；当前爬虫在解析转发按钮失败时才发现 Cookie 过期，已浪费大量请求 | Medium | 在 start_requests 开始前发送测试请求验证 Cookie 有效性；爬取过程中监测 HTTP 状态码和页面特征，发现 Cookie 失效立即停止而非继续空跑 |
| CSV 输出按关键词分目录 | 已有此功能（CsvPipeline），但需确保大量关键词时目录结构合理 | Low | 当前实现基本可用，需验证中文目录名在 Linux 下正常工作 |
| 去重机制 | 已有 DuplicatesPipeline 基于内存 set 去重；递归细化搜索时同一条微博可能被多次匹配 | Low | 当前实现可用，但 set 在内存中，重启后丢失；需结合断点续爬考虑持久化去重 |

## Differentiators

非必需但显著提升数据采集的可靠性和效率。

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| 自适应请求节流（AutoThrottle） | Scrapy 内置 AutoThrottle 可根据服务器响应时间动态调整延迟，比固定延迟更聪明：服务器响应慢时自动降速，快时适度加速 | Low | 设置 AUTOTHROTTLE_ENABLED=True，AUTOTHROTTLE_START_DELAY=15，AUTOTHROTTLE_MAX_DELAY=60，AUTOTHROTTLE_TARGET_CONCURRENCY=0.5 |
| 封禁检测与自动退避 | 检测 HTTP 403/429 或重定向到登录页等封禁信号，自动暂停爬取并等待一段时间后重试，而非盲目继续 | Medium | 自定义 Downloader Middleware 监测响应码和页面内容特征，触发封禁时指数退避（30s -> 60s -> 120s -> 暂停） |
| 进度报告与统计 | 大量关键词爬取时需要知道当前进度：已完成多少关键词、预计剩余时间、成功/失败/跳过计数 | Medium | 利用 Scrapy stats collector 或自定义 Extension，定期输出进度日志；爬取结束后生成汇总报告 |
| 移除同步 IP 查询 | 当前 get_ip() 为每条微博发起同步 HTTP 请求，严重拖慢爬虫速度且增加额外请求暴露风险 | Low | 对于地铁舆情分析场景，IP 归属地信息价值有限（微博本身已有发布位置字段）；直接禁用 get_ip 调用，字段留空 |
| 去重持久化 | 内存中的 ids_seen 在爬虫重启后丢失，结合断点续爬时会产生重复数据 | Medium | 使用文件或 SQLite 持久化已处理的微博 ID，启动时加载 |
| 请求头完整模拟 | 除 UA 外，补全 Referer、Sec-Fetch-* 系列头、Accept-Encoding 等，使请求更像真实浏览器 | Low | 在 Middleware 中构建完整的浏览器请求头模板 |
| 数据质量校验 | 检测解析出的字段是否合理（如 created_at 是否在搜索日期范围内，text 是否非空），异常数据记录日志而非静默丢弃 | Medium | 在 Pipeline 中添加验证逻辑，将异常 item 写入单独的 error log |
| 关键词分批调度 | 将 300-500 个关键词分成多批次执行，每批之间插入较长间隔（如 5-10 分钟），降低连续大量请求的封禁风险 | Medium | 自定义调度逻辑，在 start_requests 中按批次 yield，批间通过延迟请求实现间隔 |

## Anti-Features

明确不构建的功能。

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| 代理 IP 池 | 增加大量基础设施复杂度；用户只有单个账号，代理池无法解决 Cookie 限制问题；保守延迟策略已足够避免 IP 封禁 | 依靠足够长的请求间隔 + 随机化 + UA 轮换来避免封禁 |
| Cookie 池 / 多账号轮换 | 需要多个微博账号，维护成本高；当前项目规模（单次批量采集）不需要如此重装方案 | 单 Cookie + 有效性检测 + 过期后提示手动更新 |
| 数据库存储（MySQL/MongoDB） | PROJECT.md 明确列为 Out of Scope；CSV 对于后续分析足够；数据库增加部署和维护复杂度 | CSV 文件，按关键词分目录存储 |
| 图片/视频下载 | PROJECT.md 明确列为 Out of Scope；只需文本数据；媒体下载极大增加带宽消耗和存储需求，且增加封禁风险 | 在 item 中保留图片/视频 URL 字段即可，不实际下载 |
| 分布式爬虫（Scrapy-Redis） | 单机 + 保守策略即可在数天内完成全部采集；分布式架构过度工程 | 单进程 Scrapy，通过断点续爬支持长时间运行 |
| 实时推送/告警 | PROJECT.md 明确列为 Out of Scope | 爬取结束后手动检查结果 |
| Selenium/浏览器自动化 | 极大增加资源消耗和复杂度；当前 HTML 解析方式对于搜索结果页面可用 | 继续使用 Scrapy + XPath 解析 |
| 其他城市地铁数据 | PROJECT.md 限定仅深圳和广州 | 关键词列表只包含深圳和广州的线路和站点 |
| 评论/转发详情爬取 | 增加大量额外请求，显著提高封禁风险；当前需求只是舆情概览数据 | 保留转发数/评论数/点赞数的统计值即可 |

## Feature Dependencies

```
settings.py 语法修复 → 所有其他功能（配置无法加载则一切不工作）
Cookie 安全管理(.env) → Cookie 有效性检测（检测前提是能正确加载 Cookie）
完整关键词列表文件 → 断点续爬（续爬需要知道哪些关键词已完成）
完整关键词列表文件 → 关键词分批调度
保守请求延迟 → 自适应请求节流（AutoThrottle 在基础延迟上动态调整）
User-Agent 轮换 → 请求头完整模拟（UA 是请求头模拟的基础）
断点续爬 → 去重持久化（重启后需要恢复去重状态）
断点续爬 → 进度报告（报告需要知道总体进度）
Cookie 有效性检测 → 封禁检测与自动退避（检测逻辑可复用）
```

## MVP Recommendation

**第一优先级** -- 修复阻塞问题，让爬虫能跑起来：
1. settings.py 语法修复（全角逗号）
2. Cookie 安全管理（.env 迁移）
3. 完整关键词列表文件

**第二优先级** -- 防封策略，让爬虫能安全地跑：
4. 保守请求延迟（15-20s + 随机化）
5. User-Agent 轮换
6. Cookie 有效性检测
7. 移除同步 IP 查询（减少请求量）

**第三优先级** -- 可靠性，让爬虫能长时间稳定运行：
8. 断点续爬
9. 去重持久化
10. 封禁检测与自动退避

**Defer:**
- 自适应请求节流（AutoThrottle）：可以在基础版本验证后再启用，风险较低
- 进度报告：nice-to-have，不影响数据采集
- 数据质量校验：可在采集完成后对 CSV 做后处理
- 关键词分批调度：如果断点续爬 + 保守延迟已足够，则不需要
- 请求头完整模拟：UA 轮换通常已足够，完整模拟是锦上添花

## Sources

- [dataabc/weibo-search GitHub](https://github.com/dataabc/weibo-search) -- 上游项目源码和文档
- [weibo-search Issue #45 - 50页限制](https://github.com/dataabc/weibo-search/issues/45)
- [weibo-search Issue #99 - 数据越爬越少](https://github.com/dataabc/weibo-search/issues/99)
- [weibo-search Issue #574 - 爬取信息缺失](https://github.com/dataabc/weibo-search/issues/574)
- [dataabc/weibo-crawler Issue #226 - 被ban](https://github.com/dataabc/weibo-crawler/issues/226)
- [Scrapy 随机 User-Agent 设置](https://blog.csdn.net/ljh574649119/article/details/137870438)
- [Scrapy 断点续爬实现](https://blog.csdn.net/qq_41880168/article/details/109179457)
- [微博 Cookie 获取文档](https://github.com/dataabc/weiboSpider/blob/master/docs/cookie.md)
- [Flamingo Proxies - 2025 Anti-Ban Guide](https://flamingoproxies.com/blogs/how-to-avoid-ip-bans-web-scraping-2025-proxy-guide/)
- [Scrapy AutoThrottle 文档](https://docs.scrapy.org/en/latest/)
