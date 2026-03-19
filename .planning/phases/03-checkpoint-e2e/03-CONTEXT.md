# Phase 3: 断点续爬与端到端验证 - Context

**Gathered:** 2026-03-20
**Status:** Ready for planning

<domain>
## Phase Boundary

实现基于文件的断点续爬机制（记录已完成的 keyword+date 分片），提升日志级别到 INFO，并通过端到端试爬验证整个采集流程可正常输出 CSV。

</domain>

<decisions>
## Implementation Decisions

### Claude's Discretion
All implementation choices are at Claude's discretion — pure infrastructure phase

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- `weibo/spiders/search.py` — 搜索爬虫，start_requests() 按 keyword+date 生成请求，Phase 2 已添加 Cookie 验证
- `weibo/pipelines.py` — DuplicatesPipeline + CsvPipeline 已有
- `weibo/settings.py` — DOWNLOAD_DELAY=15, RANDOMIZE_DOWNLOAD_DELAY=True, LOG_LEVEL='ERROR'

### Established Patterns
- 按 keyword + date 分片生成请求（start_requests → parse → parse_by_day）
- CsvPipeline 按关键词分目录存储
- Scrapy 标准 spider 生命周期

### Integration Points
- start_requests() 中需加入已完成分片过滤逻辑
- parse_by_day/parse_by_hour 完成后需记录进度
- LOG_LEVEL 需从 ERROR 改为 INFO
- spider_closed signal 可用于最终进度报告

</code_context>

<specifics>
## Specific Ideas

No specific requirements — infrastructure phase

</specifics>

<deferred>
## Deferred Ideas

None

</deferred>
