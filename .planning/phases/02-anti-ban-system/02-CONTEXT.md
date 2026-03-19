# Phase 2: 防封体系建设 - Context

**Gathered:** 2026-03-20
**Status:** Ready for planning

<domain>
## Phase Boundary

为爬虫构建完整的反封禁能力：请求间隔随机化、User-Agent 轮换、Cookie 有效性验证、封禁信号检测与指数退避。纯基础设施阶段。

</domain>

<decisions>
## Implementation Decisions

### Claude's Discretion
All implementation choices are at Claude's discretion — pure infrastructure phase

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- `weibo/settings.py` — 已修复，Cookie 从 .env 加载，DOWNLOAD_DELAY=10
- `weibo/middlewares.py` — 中间件文件，可添加 UA 轮换和退避逻辑
- `weibo/spiders/search.py` — 搜索爬虫，`get_ip()` 方法使用同步 `requests.get()` 调用（需移除/替换，SAFE-03）
- `requirements.txt` — 已更新，包含 scrapy、python-dotenv 等

### Established Patterns
- Scrapy 中间件架构（downloader middlewares）
- Cookie 通过 DEFAULT_REQUEST_HEADERS 传递
- DOWNLOAD_DELAY + RANDOMIZE_DOWNLOAD_DELAY 是 Scrapy 原生配置

### Integration Points
- settings.py DOWNLOAD_DELAY 和 RANDOMIZE_DOWNLOAD_DELAY 配置
- DOWNLOADER_MIDDLEWARES 注册自定义中间件
- spider 的 start_requests() 方法可加入 Cookie 验证逻辑

</code_context>

<specifics>
## Specific Ideas

No specific requirements — infrastructure phase

</specifics>

<deferred>
## Deferred Ideas

None

</deferred>
