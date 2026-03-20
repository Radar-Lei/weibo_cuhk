# Phase 4: 城市分组输出 - Context

**Gathered:** 2026-03-20
**Status:** Ready for planning

<domain>
## Phase Boundary

本阶段将爬取结果按城市（深圳/广州）和月份自动组织到独立目录和文件中。涉及关键词文件拆分、Spider 城市感知、CsvPipeline 路由逻辑、断点续爬适配。

</domain>

<decisions>
## Implementation Decisions

### 关键词管理
- 将现有 `keyword_list.txt` 拆分为 `keywords_shenzhen.txt` 和 `keywords_guangzhou.txt` 两个独立文件
- settings.py 新增 `CITY_KEYWORDS` 字典配置：`{'shenzhen': 'keywords_shenzhen.txt', 'guangzhou': 'keywords_guangzhou.txt'}`
- 保留原 `KEYWORD_LIST` 配置项作为向后兼容默认值，新 `CITY_KEYWORDS` 配置优先
- 城市归属按文件来源自动确定（关键词在哪个城市文件中就属于哪个城市）

### 输出路径与文件命名
- 输出根目录改为 `results/`（英文）
- 城市子目录使用拼音小写：`results/shenzhen/`、`results/guangzhou/`
- CSV 文件按月份命名：`{YYYY-MM}.csv`（如 `results/shenzhen/2025-11.csv`）
- 月份从微博的 `created_at`（发布时间）字段提取年月

### 爬虫运行模式
- 单次运行同时采集所有配置城市的关键词
- 断点续爬的 shard key 扩展为 `(city, keyword, date)` 三元组
- 去重保持全局（`DuplicatesPipeline` 不变）
- Spider yield 的字典增加 `'city'` 字段，由 spider 根据当前关键词文件来源注入

### Claude's Discretion
无 — 所有决策已由用户确认

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- `weibo/utils/util.py:get_keyword_list()` — 从文件读取关键词列表，可复用
- `weibo/pipelines.py:CsvPipeline` — 现有 CSV 输出管道，需修改路由逻辑
- `weibo/spiders/search.py:SearchSpider` — 现有爬虫类，需扩展支持多城市关键词

### Established Patterns
- 配置通过 `settings.py` 集中管理，spider 通过 `get_project_settings()` 读取
- item 以 `{'weibo': WeiboItem, 'keyword': keyword}` 字典形式在 pipeline 间传递
- 断点续爬使用 `checkpoint.json` 存储已完成分片集合
- CSV 输出使用 `csv.writer` + `utf-8-sig` 编码

### Integration Points
- `settings.py` — 新增 `CITY_KEYWORDS` 配置项
- `SearchSpider` 类级属性 — 关键词加载逻辑需重构支持多城市
- `CsvPipeline.process_item()` — 输出路径计算需要 city 和 created_at 信息
- `_mark_shard_complete()` / `_is_shard_completed()` — shard key 需扩展

</code_context>

<specifics>
## Specific Ideas

需求文档中明确指定的路径格式：`results/shenzhen/2025-11.csv`

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>
