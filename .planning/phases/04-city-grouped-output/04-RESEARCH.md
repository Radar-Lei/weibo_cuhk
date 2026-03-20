# Phase 4: 城市分组输出 - Research

**Researched:** 2026-03-20
**Domain:** Scrapy pipeline 路由 / 关键词文件拆分 / 断点续爬适配
**Confidence:** HIGH

## Summary

本阶段的核心任务是将现有的单一关键词文件和平面 CSV 输出改造为按城市分组的架构。涉及四个修改点：(1) 拆分关键词文件，(2) Spider 增加城市感知能力，(3) CsvPipeline 按城市+月份路由输出，(4) checkpoint shard key 扩展为三元组。

现有代码结构清晰，改动范围可控。关键词文件 `keyword_list.txt` 已自然分为深圳和广州两段（深圳线路+站点在前，广州线路+站点在后），可以直接拆分。Spider 的 `_generate_search_requests` 方法已通过 `meta` 字典传递 `keyword` 和 `date`，只需增加 `city` 字段。CsvPipeline 当前将所有结果写入 `结果文件/{keyword}/{keyword}.csv`，需改为 `results/{city}/{YYYY-MM}.csv`。

**Primary recommendation:** 按 "关键词文件拆分 -> settings.py 配置 -> Spider 多城市加载 -> Pipeline 路由 -> checkpoint 适配" 的顺序实施，每步可独立验证。

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- 将现有 `keyword_list.txt` 拆分为 `keywords_shenzhen.txt` 和 `keywords_guangzhou.txt` 两个独立文件
- settings.py 新增 `CITY_KEYWORDS` 字典配置：`{'shenzhen': 'keywords_shenzhen.txt', 'guangzhou': 'keywords_guangzhou.txt'}`
- 保留原 `KEYWORD_LIST` 配置项作为向后兼容默认值，新 `CITY_KEYWORDS` 配置优先
- 城市归属按文件来源自动确定（关键词在哪个城市文件中就属于哪个城市）
- 输出根目录改为 `results/`（英文）
- 城市子目录使用拼音小写：`results/shenzhen/`、`results/guangzhou/`
- CSV 文件按月份命名：`{YYYY-MM}.csv`（如 `results/shenzhen/2025-11.csv`）
- 月份从微博的 `created_at`（发布时间）字段提取年月
- 单次运行同时采集所有配置城市的关键词
- 断点续爬的 shard key 扩展为 `(city, keyword, date)` 三元组
- 去重保持全局（`DuplicatesPipeline` 不变）
- Spider yield 的字典增加 `'city'` 字段，由 spider 根据当前关键词文件来源注入

### Claude's Discretion
无 -- 所有决策已由用户确认

### Deferred Ideas (OUT OF SCOPE)
None
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| OUTPUT-01 | 为深圳和广州分别创建独立的关键词列表文件 | 现有 keyword_list.txt 已自然分段，拆分逻辑明确；settings.py CITY_KEYWORDS 配置方案已确定 |
| OUTPUT-02 | 爬取结果按城市分目录存放 | CsvPipeline.process_item 需根据 item['city'] 路由到 results/{city}/ 目录 |
| OUTPUT-03 | 每个城市目录内按月份分文件 | 从 item['weibo']['created_at'] 提取 YYYY-MM，生成 results/{city}/{YYYY-MM}.csv |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Scrapy | 已安装 | 爬虫框架 | 项目已使用，不需要额外安装 |
| Python csv | 标准库 | CSV 写入 | 项目已使用 csv.writer |
| Python os | 标准库 | 路径和目录操作 | 项目已使用 os.makedirs |

### Supporting
无需新增任何依赖。所有改动仅涉及现有代码的重构。

## Architecture Patterns

### 修改后的项目结构
```
weibo/
├── settings.py              # 新增 CITY_KEYWORDS 配置
├── spiders/
│   └── search.py            # 多城市关键词加载 + city 注入
├── pipelines.py             # CsvPipeline 按城市+月份路由
├── utils/
│   └── util.py              # get_keyword_list() 复用，无需修改
└── items.py                 # 无需修改（city 通过 dict 传递，不在 WeiboItem 中）
keywords_shenzhen.txt         # 深圳关键词（从 keyword_list.txt 拆出）
keywords_guangzhou.txt        # 广州关键词（从 keyword_list.txt 拆出）
results/
├── shenzhen/
│   ├── 2025-11.csv
│   └── 2025-12.csv
└── guangzhou/
    ├── 2025-11.csv
    └── 2025-12.csv
```

### Pattern 1: 城市关键词加载（Spider 类级属性）

**What:** 现有 Spider 在类级属性中加载 `KEYWORD_LIST` 单个文件。需要改为遍历 `CITY_KEYWORDS` 字典，为每个城市加载关键词，并建立 keyword -> city 的反向映射。

**When to use:** Spider 初始化阶段。

**Example:**
```python
# 在 SearchSpider 类体中
settings = get_project_settings()
city_keywords_config = settings.get('CITY_KEYWORDS', None)

if city_keywords_config:
    keyword_list = []
    keyword_city_map = {}  # keyword -> city 反向映射
    for city, filepath in city_keywords_config.items():
        if not os.path.isabs(filepath):
            filepath = os.getcwd() + os.sep + filepath
        if not os.path.isfile(filepath):
            sys.exit('不存在%s文件' % filepath)
        city_kws = util.get_keyword_list(filepath)
        for kw in city_kws:
            keyword_city_map[kw] = city
        keyword_list.extend(city_kws)
else:
    # 向后兼容：使用原有 KEYWORD_LIST
    keyword_list = settings.get('KEYWORD_LIST')
    # ... 原有逻辑 ...
    keyword_city_map = {}
```

### Pattern 2: item 字典增加 city 字段

**What:** Spider 在 yield item 时注入 city 字段。Pipeline 根据此字段路由。

**Example:**
```python
# parse_weibo 中，yield 处改为：
yield {
    'weibo': weibo,
    'keyword': keyword,
    'city': self.keyword_city_map.get(keyword, 'unknown'),
}
```

### Pattern 3: CsvPipeline 按城市+月份路由

**What:** 从 item 的 city 字段和 weibo['created_at'] 提取路由信息。

**Example:**
```python
def process_item(self, item, spider):
    city = item.get('city', '')
    created_at = item['weibo']['created_at']  # 格式: "2025-11-15 14:30"
    month = created_at[:7]  # "2025-11"

    if city:
        base_dir = os.path.join('results', city)
        file_path = os.path.join(base_dir, month + '.csv')
    else:
        # 向后兼容：无 city 时使用旧路径
        base_dir = '结果文件' + os.sep + item['keyword']
        file_path = base_dir + os.sep + item['keyword'] + '.csv'

    if not os.path.isdir(base_dir):
        os.makedirs(base_dir)
    # ... 写 CSV 逻辑不变 ...
```

### Pattern 4: checkpoint shard key 扩展

**What:** 将 `(keyword, date)` 二元组扩展为 `(city, keyword, date)` 三元组。

**关键注意事项:** 需要兼容旧的 checkpoint.json 格式。如果文件中存储的是二元组，升级后不能崩溃。

**Example:**
```python
def _mark_shard_complete(self, city, keyword, date):
    self._completed_shards.add((city, keyword, date))
    self._save_checkpoint()

def _is_shard_completed(self, city, keyword, date):
    return (city, keyword, date) in self._completed_shards

def _load_checkpoint(self):
    if os.path.isfile(self.CHECKPOINT_FILE):
        with open(self.CHECKPOINT_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # 兼容旧格式：二元组自动忽略（不匹配三元组即可）
            return set(tuple(item) for item in data)
    return set()
```

### Anti-Patterns to Avoid
- **在 WeiboItem 中增加 city 字段:** 不必要。city 信息通过 item dict 的顶层 key 传递（与 keyword 同级），不需要修改 Scrapy Item 定义。
- **硬编码城市列表:** 城市列表应完全由 settings.py 中 `CITY_KEYWORDS` 字典的 key 驱动，不要在代码中硬编码 `'shenzhen'` 和 `'guangzhou'`。
- **重复解析 keyword_list.txt:** 不要在 Pipeline 中再次读取关键词文件来判断城市归属。城市信息应由 Spider 在 yield 时一次性注入。

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| 日期解析 | 自定义月份提取 | `created_at[:7]` 字符串切片 | created_at 已被 standardize_date 格式化为 `YYYY-MM-DD HH:MM`，直接切片即可 |
| 目录创建 | 递归检查 | `os.makedirs(path, exist_ok=True)` | 使用 exist_ok=True 避免竞态条件 |
| 关键词文件读取 | 新的读取函数 | `util.get_keyword_list()` | 已有的函数完全满足需求 |

## Common Pitfalls

### Pitfall 1: keyword 中 `#` 号转义后导致 city 映射失败
**What goes wrong:** Spider 类级属性中对 `#` 号关键词做了 `%23` 替换（第 32-33 行），替换后的 keyword 与 `keyword_city_map` 中的原始 key 不匹配。
**Why it happens:** 映射表在 `%23` 替换之前建立，但 meta 中传递的是替换后的 keyword。
**How to avoid:** 在建立 `keyword_city_map` 时，同时对替换后的 keyword 也建立映射；或者在 `%23` 替换循环中同步更新映射。
**Warning signs:** `item['city']` 返回 `'unknown'` 或空值。

### Pitfall 2: `created_at` 格式异常导致月份提取失败
**What goes wrong:** `standardize_date()` 返回的日期通常为 `YYYY-MM-DD HH:MM` 格式，但如果输入异常，可能返回不规则字符串。
**Why it happens:** 微博页面偶尔返回异常时间格式。
**How to avoid:** 在 Pipeline 中对 `created_at[:7]` 做基本格式校验（如正则匹配 `\d{4}-\d{2}`），异常时使用 fallback 值。
**Warning signs:** 生成了名称异常的 CSV 文件。

### Pitfall 3: 旧 checkpoint.json 二元组与新三元组不兼容
**What goes wrong:** 升级后 `_is_shard_completed` 永远返回 False（因为旧数据是二元组，新查询是三元组），导致所有分片重新爬取。
**Why it happens:** JSON 反序列化后的 tuple 长度不匹配。
**How to avoid:** 这是预期行为 -- 旧 checkpoint 数据可以忽略。但应在日志中提示用户"检测到旧格式 checkpoint，建议删除后重新运行"。或者直接在迁移时清空 checkpoint。
**Warning signs:** 日志大量显示"跳过已完成分片"为 0。

### Pitfall 4: meta 中 city 未传播到所有回调
**What goes wrong:** `parse_by_day` -> `parse_by_hour` -> `parse_by_hour_province` -> `parse_page` 链条中，如果某个环节未在 meta 中传递 city，下游 parse_weibo yield 的 item 会丢失 city 信息。
**Why it happens:** 现有代码的 meta 传递已经有类似的 keyword/province 模式，但 city 是新增字段，容易遗漏。
**How to avoid:** 在所有 `scrapy.Request(meta={...})` 调用中加入 `'city': ...`，并在 `parse_weibo` 中通过 `response.meta.get('city')` 获取。
**Warning signs:** 部分 item 的 city 为空。

### Pitfall 5: CSV header 写入竞态（多个月份文件并发创建）
**What goes wrong:** Scrapy 是异步框架，多个 response 可能同时触发同一个新 CSV 文件的创建，导致 header 被写入多次。
**Why it happens:** 现有代码通过 `os.path.isfile` 检测是否首次写入，在并发场景下不可靠。
**How to avoid:** 实际上 Scrapy pipeline 的 `process_item` 是在单线程 reactor 中调用的，不存在真正的并发。此问题在 Scrapy 中不会发生。但仍建议使用 `exist_ok=True` 来创建目录。

## Code Examples

### 关键词文件拆分点

现有 `keyword_list.txt` 的结构分析：
- 第 1-30 行：深圳地铁线路名称（30 个）
- 第 31-327 行：深圳地铁站名（约 297 个，格式 "站名 地铁"）
- 第 328-346 行：广州地铁线路名称（19 个，含广佛线和 APM 线）
- 第 347-结尾：广州地铁站名（约 300+ 个）

拆分方法：深圳部分包含所有以"深圳"开头的线路和不以"广"开头的站名；广州部分包含所有以"广"开头的线路（含广佛线）和广州段站名。实际上更简单的方式是在文件中找到 `广州地铁1号线` 这一行作为分割点。

### settings.py 新增配置
```python
# 城市关键词配置（优先于 KEYWORD_LIST）
CITY_KEYWORDS = {
    'shenzhen': 'keywords_shenzhen.txt',
    'guangzhou': 'keywords_guangzhou.txt',
}
```

### _generate_search_requests 中传递 city
```python
def _generate_search_requests(self):
    start_date = datetime.strptime(self.start_date, '%Y-%m-%d')
    end_date = datetime.strptime(self.end_date, '%Y-%m-%d')

    for keyword in self.keyword_list:
        city = self.keyword_city_map.get(keyword, '')
        # ... 日期循环 ...
        yield scrapy.Request(
            url=url,
            callback=self.parse_by_day,
            meta={
                'base_url': base_url,
                'keyword': keyword,
                'date': date_str,
                'city': city,  # 新增
            })
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| 单一 keyword_list.txt | 按城市拆分的关键词文件 | Phase 4 | Spider 需遍历多文件 |
| `结果文件/{keyword}/` 输出 | `results/{city}/{YYYY-MM}.csv` | Phase 4 | Pipeline 路由逻辑重写 |
| `(keyword, date)` shard key | `(city, keyword, date)` shard key | Phase 4 | checkpoint 格式变更 |

## Open Questions

1. **旧 checkpoint.json 迁移策略**
   - What we know: 新格式为三元组，旧格式为二元组，不兼容
   - What's unclear: 用户是否希望自动迁移或直接重置
   - Recommendation: 直接忽略旧格式条目（三元组不匹配二元组自然跳过），文档中提示用户可删除旧 checkpoint 重新开始

2. **旧 `结果文件/` 目录是否清理**
   - What we know: 新输出路径为 `results/`，旧路径为 `结果文件/`
   - What's unclear: 是否需要代码处理旧目录
   - Recommendation: 不自动清理，由用户手动处理旧数据

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.2 |
| Config file | 无独立配置文件，使用默认 |
| Quick run command | `python -m pytest tests/ -x -q` |
| Full suite command | `python -m pytest tests/ -v` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| OUTPUT-01 | keywords_shenzhen.txt 和 keywords_guangzhou.txt 存在且内容正确 | unit | `python -m pytest tests/test_city_keywords.py -x` | Wave 0 |
| OUTPUT-01 | settings.py 包含 CITY_KEYWORDS 配置 | unit | `python -m pytest tests/test_city_keywords.py -x` | Wave 0 |
| OUTPUT-02 | CsvPipeline 按 city 路由到 results/{city}/ | unit | `python -m pytest tests/test_city_output.py -x` | Wave 0 |
| OUTPUT-03 | CsvPipeline 按月份生成 {YYYY-MM}.csv | unit | `python -m pytest tests/test_city_output.py -x` | Wave 0 |
| ALL | Spider yield 包含 city 字段 | unit | `python -m pytest tests/test_city_output.py -x` | Wave 0 |
| ALL | checkpoint shard key 为三元组 | unit | `python -m pytest tests/test_city_output.py -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `python -m pytest tests/ -x -q`
- **Per wave merge:** `python -m pytest tests/ -v`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/test_city_keywords.py` -- 验证拆分后的关键词文件和 CITY_KEYWORDS 配置
- [ ] `tests/test_city_output.py` -- 验证 Pipeline 路由、item city 字段、checkpoint 三元组
- [ ] 需更新 `tests/test_keywords.py` -- 现有测试假设单一 keyword_list.txt，需适配新结构
- [ ] 需更新 `tests/test_settings.py::test_keyword_list_is_file` -- 需兼容 CITY_KEYWORDS 配置

## Sources

### Primary (HIGH confidence)
- 项目源码直接分析：`weibo/spiders/search.py`、`weibo/pipelines.py`、`weibo/settings.py`、`weibo/utils/util.py`
- 项目现有测试：`tests/test_keywords.py`、`tests/test_settings.py`、`tests/test_spider_safety.py`
- 现有 `keyword_list.txt` 内容分析（确认深圳/广州关键词的自然分段点）

### Secondary (MEDIUM confidence)
- Scrapy pipeline 执行模型：process_item 在 Twisted reactor 单线程中串行执行，无真正并发

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - 无需新增依赖，全部基于现有代码重构
- Architecture: HIGH - 所有修改点已通过源码分析明确定位
- Pitfalls: HIGH - 基于对现有代码逻辑的深入分析

**Research date:** 2026-03-20
**Valid until:** 2026-04-20 (稳定项目，30天有效)
