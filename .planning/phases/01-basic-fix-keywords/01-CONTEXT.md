# Phase 1: 基础修复与关键词准备 - Context

**Gathered:** 2026-03-20
**Status:** Ready for planning

<domain>
## Phase Boundary

修复爬虫基础问题（语法错误、Cookie 安全管理）并准备完整的搜索关键词输入文件。纯基础设施阶段。

</domain>

<decisions>
## Implementation Decisions

### Claude's Discretion
All implementation choices are at Claude's discretion — pure infrastructure phase

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- `weibo/settings.py` — 主配置文件，包含 Cookie（第14行硬编码）、关键词列表、日期范围等
- `weibo/spiders/search.py` — 搜索爬虫，已支持从外部文件读取关键词列表（`util.get_keyword_list()`）
- `weibo/utils/util.py` — 工具函数，包含 `get_keyword_list()` 等

### Established Patterns
- Scrapy 标准项目结构（settings.py, spiders/, pipelines/, middlewares/）
- 关键词支持列表或文件路径两种形式（`KEYWORD_LIST` 配置项）
- Cookie 通过 `DEFAULT_REQUEST_HEADERS` 中的 `cookie` 字段传递

### Integration Points
- `settings.py` 第24行有全角逗号 `}，` 导致语法错误
- Cookie 当前硬编码在 settings.py，需迁移到 .env
- `KEYWORD_LIST` 当前为内嵌列表 `['深圳 地铁']`，需改为指向外部文件

</code_context>

<specifics>
## Specific Ideas

No specific requirements — infrastructure phase

</specifics>

<deferred>
## Deferred Ideas

None

</deferred>
