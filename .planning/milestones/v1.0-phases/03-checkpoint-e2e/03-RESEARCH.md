# Phase 3: 断点续爬与端到端验证 - Research

**Researched:** 2026-03-20
**Domain:** Scrapy 断点续爬机制 / 文件持久化 / 日志配置
**Confidence:** HIGH

## Summary

本阶段的核心任务是为爬虫增加基于文件的断点续爬能力，使已完成的 (keyword, date) 分片在重启后被跳过，同时将日志级别提升到 INFO 以便监控运行状态，最终通过端到端验证确认整个采集流程可正常输出 CSV。

技术实现无需引入新的外部依赖。核心方案是：使用 JSON 文件记录已完成分片集合，在 `_generate_search_requests()` 中过滤已完成分片，在分片的所有页面爬取完成后通过回调标记完成并立即写入文件。Scrapy 的 `spider_closed` signal 可用于输出最终进度报告。

**Primary recommendation:** 在 spider 中新增 `CheckpointManager` 类（或直接作为 spider 方法），用 JSON 文件持久化 `set()` 形式的已完成分片。每个分片完成时调用 `flush()` 写入磁盘。不需要额外的第三方库。

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| RESUME-01 | 实现基于文件的进度记录，记录已完成的 (keyword, date) 组合 | JSON 文件存储 set of tuples，见 Architecture Patterns |
| RESUME-02 | 爬虫启动时自动加载进度文件，跳过已完成的分片 | `_generate_search_requests()` 中过滤逻辑，见 Code Examples |
| RESUME-03 | 每完成一个分片后立即持久化进度 | 分片完成回调 + `json.dump` flush，见 Architecture Patterns |
| RUN-01 | 日志级别从 ERROR 提升到 INFO，记录关键运行信息 | `settings.py` 中 `LOG_LEVEL = 'INFO'`，spider 中添加 `self.logger.info()` 调用 |
| RUN-02 | 爬虫可通过 `scrapy crawl search` 正常启动并输出 CSV 数据 | 端到端验证：缩小日期范围 + 少量关键词试爬 |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| scrapy | >=2.12 | 爬虫框架（已安装） | 项目基础框架 |
| json (stdlib) | N/A | 进度文件序列化 | 无需额外依赖，人可读，支持增量更新 |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| pytest | >=7.0 | 单元测试（已安装） | 验证 checkpoint 逻辑 |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| JSON 文件 | SQLite | 过度工程，JSON 对 set of tuples 足够 |
| JSON 文件 | CSV/文本行 | JSON 结构化更好，原子写入更安全 |
| 自定义 checkpoint | Scrapy JOBDIR | JOBDIR 基于 request fingerprint，无法按 (keyword, date) 粒度恢复 |

**Installation:**
```bash
# 无需安装新依赖
```

## Architecture Patterns

### Recommended Project Structure
```
weibo/
├── spiders/
│   └── search.py        # 添加 checkpoint 加载/过滤/保存逻辑
├── settings.py          # LOG_LEVEL 改为 INFO
└── checkpoint.json      # 运行时生成的进度文件（gitignore）
```

### Pattern 1: Checkpoint Manager（内嵌于 Spider）
**What:** 在 SearchSpider 中管理已完成分片的加载、查询和持久化
**When to use:** 本项目的断点续爬场景
**Example:**
```python
import json
import os

class SearchSpider(scrapy.Spider):
    CHECKPOINT_FILE = 'checkpoint.json'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._completed_shards = self._load_checkpoint()

    def _load_checkpoint(self):
        """加载已完成分片集合"""
        if os.path.isfile(self.CHECKPOINT_FILE):
            with open(self.CHECKPOINT_FILE, 'r') as f:
                data = json.load(f)
                return set(tuple(item) for item in data)
        return set()

    def _save_checkpoint(self):
        """持久化已完成分片到文件"""
        with open(self.CHECKPOINT_FILE, 'w') as f:
            json.dump(list(self._completed_shards), f, ensure_ascii=False)

    def _mark_shard_complete(self, keyword, date):
        """标记分片完成并立即持久化"""
        self._completed_shards.add((keyword, date))
        self._save_checkpoint()
        self.logger.info('分片完成: keyword=%s, date=%s (已完成 %d 个)',
                        keyword, date, len(self._completed_shards))

    def _is_shard_completed(self, keyword, date):
        return (keyword, date) in self._completed_shards
```

### Pattern 2: 分片完成检测
**What:** 判断一个 (keyword, date) 分片何时"完成"
**When to use:** 在爬取流程中确定何时标记分片

**关键分析 —— 现有爬取流程：**

1. `_generate_search_requests()` 生成每个 keyword 的整体日期范围请求
2. `parse()` 判断结果数量，若超阈值则按天拆分 → `parse_by_day()`
3. `parse_by_day()` 判断结果数量，若超阈值则按小时拆分 → `parse_by_hour()`
4. 最终都汇聚到 `parse_page()` 逐页解析

**难点：** 一个 (keyword, date) 分片可能产生多个请求（多页、多小时），无法在单个回调中确定分片是否全部完成。

**推荐方案：** 在 `_generate_search_requests()` 层面按天生成请求（而非整体日期范围），这样每个 keyword+date 天级请求在其回调链全部结束后即可标记完成。具体做法：
- 修改 `_generate_search_requests()` 直接按天迭代，每天生成一个请求
- 在 `parse()` / `parse_by_day()` 的 meta 中传递 `shard_key = (keyword, date)`
- 使用引用计数或回调追踪：在 parse_page 中检测无 next_url 时，通过 meta 回传标记

**更简单的替代方案：** 因为现有代码 `parse()` 在 `page_count >= further_threshold` 时按天拆分并调用 `parse_by_day`，而 `parse_by_day` 的 meta 中已有 `date` 字段。可以在每个天级请求的**第一个响应到达时**就标记该分片为已开始，然后在该关键词-日期的所有页面爬完后标记为完成。

**最简方案（推荐）：** 直接在 `_generate_search_requests()` 中按天迭代生成请求，跳过已完成分片。分片完成的判断点设在 parse_by_day/parse 的"结果为空"或"最后一页（无 next）"时。对于按小时拆分的情况，在每个小时的最后一页完成后检查该天的所有小时是否都已处理。

**实际上最务实的做法是：** 将 `_generate_search_requests()` 改为直接按天生成请求（当前代码在 `parse()` 中如果超阈值才按天拆，但我们可以直接在生成阶段就按天拆，这样每个请求天然就是 keyword+date 粒度）。然后在该天级请求进入 parse_by_day 流程时，把 shard_key 传递到 meta 中，在最终的 parse_page 的"无下一页"分支标记完成。

### Pattern 3: 原子写入保护
**What:** 防止写入进度文件时断电导致文件损坏
**When to use:** 每次 `_save_checkpoint()` 调用
**Example:**
```python
import tempfile

def _save_checkpoint(self):
    """原子写入：先写临时文件再 rename"""
    dir_name = os.path.dirname(os.path.abspath(self.CHECKPOINT_FILE))
    fd, tmp_path = tempfile.mkstemp(dir=dir_name, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(list(self._completed_shards), f, ensure_ascii=False)
        os.replace(tmp_path, self.CHECKPOINT_FILE)
    except:
        os.unlink(tmp_path)
        raise
```

### Anti-Patterns to Avoid
- **在 item 级别标记分片完成：** 一个分片包含多个 item，不能在收到第一个 item 就标记完成
- **使用 Scrapy JOBDIR：** JOBDIR 持久化的是请求队列和指纹，不支持按 (keyword, date) 语义恢复
- **在内存中积累进度最后统一写入：** 断电会丢失所有进度，违反 RESUME-03

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| 进度序列化格式 | 自定义二进制格式 | JSON (`json` stdlib) | 人可读、调试友好、Python 原生支持 |
| 原子文件写入 | 直接 `open().write()` | `tempfile.mkstemp` + `os.replace` | `os.replace` 在 POSIX 上是原子操作 |
| 日志格式化 | 自定义 print 输出 | Scrapy 内置 `self.logger` | 统一格式、级别过滤、时间戳 |

**Key insight:** 本阶段所有功能都可用 Python 标准库实现，无需引入任何新依赖。

## Common Pitfalls

### Pitfall 1: 分片完成判断时机错误
**What goes wrong:** 在收到分片的第一个响应就标记完成，导致重启后跳过未爬完的分片
**Why it happens:** 混淆了"分片开始"和"分片完成"
**How to avoid:** 分片完成必须在该分片的所有页面（包括按小时拆分后的所有页面）都爬完后才标记
**Warning signs:** 重启后数据量明显少于首次运行

### Pitfall 2: JSON 序列化 set/tuple
**What goes wrong:** `json.dump(set())` 报错，`json.load()` 返回 list of list 而非 set of tuple
**Why it happens:** JSON 不支持 set 和 tuple 类型
**How to avoid:** 保存时 `list(set_data)`，加载时 `set(tuple(item) for item in data)`
**Warning signs:** TypeError 或 `in` 查找失败

### Pitfall 3: 进度文件路径不一致
**What goes wrong:** 从不同工作目录启动爬虫导致读取不到进度文件
**Why it happens:** 使用相对路径
**How to avoid:** 将进度文件路径基于项目根目录（scrapy.cfg 所在目录）或使用 settings 配置
**Warning signs:** 重启后不跳过已完成分片

### Pitfall 4: print 语句残留
**What goes wrong:** 现有代码中大量使用 `print()` 而非 `self.logger`，日志级别设置不生效
**Why it happens:** 原始代码风格
**How to avoid:** 将所有 `print()` 调用替换为 `self.logger.info()` / `self.logger.warning()`
**Warning signs:** LOG_LEVEL=INFO 设置后仍看到 print 输出混在日志中

### Pitfall 5: 按天拆分请求的粒度问题
**What goes wrong:** 当前 `_generate_search_requests()` 生成整个日期范围的请求，`parse()` 内部才按天拆分，导致 checkpoint 粒度难以对齐
**Why it happens:** 原始设计未考虑断点续爬
**How to avoid:** 修改 `_generate_search_requests()` 直接按天生成请求，每个请求对应一个 (keyword, date) 分片
**Warning signs:** 无法在分片级别恢复

## Code Examples

### 修改 _generate_search_requests() 支持按天生成 + 跳过已完成分片
```python
# Source: 基于现有 search.py 代码结构
def _generate_search_requests(self):
    """生成搜索请求，按天拆分，跳过已完成分片。"""
    start_date = datetime.strptime(self.start_date, '%Y-%m-%d')
    end_date = datetime.strptime(self.end_date, '%Y-%m-%d')
    total_shards = 0
    skipped_shards = 0

    for keyword in self.keyword_list:
        current_date = start_date
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            total_shards += 1

            if self._is_shard_completed(keyword, date_str):
                skipped_shards += 1
                self.logger.info('跳过已完成分片: keyword=%s, date=%s',
                                keyword, date_str)
                current_date += timedelta(days=1)
                continue

            start_str = date_str + '-0'
            next_date = current_date + timedelta(days=1)
            end_str = next_date.strftime('%Y-%m-%d') + '-0'

            base_url = 'https://s.weibo.com/weibo?q=%s' % keyword
            url = base_url + self.weibo_type
            url += self.contain_type
            url += '&timescope=custom:{}:{}&page=1'.format(start_str, end_str)

            yield scrapy.Request(
                url=url,
                callback=self.parse_by_day,
                meta={
                    'base_url': base_url,
                    'keyword': keyword,
                    'date': date_str,
                })

            current_date += timedelta(days=1)

    self.logger.info('分片统计: 总计 %d, 跳过 %d, 待爬 %d',
                    total_shards, skipped_shards,
                    total_shards - skipped_shards)
```

### 日志级别修改
```python
# settings.py
LOG_LEVEL = 'INFO'
```

### spider_closed 信号用于最终报告
```python
# Source: https://docs.scrapy.org/en/latest/topics/signals.html
from scrapy import signals

@classmethod
def from_crawler(cls, crawler, *args, **kwargs):
    spider = super().from_crawler(crawler, *args, **kwargs)
    crawler.signals.connect(spider._on_spider_closed,
                           signal=signals.spider_closed)
    return spider

def _on_spider_closed(self, reason):
    self.logger.info('爬虫关闭 (reason=%s), 已完成分片: %d',
                    reason, len(self._completed_shards))
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Scrapy JOBDIR | 自定义 checkpoint 文件 | N/A | JOBDIR 按 request fingerprint 恢复，无法按语义分片恢复 |
| print() 调试 | self.logger.info() | Scrapy 2.x | 统一日志格式、级别控制、文件输出 |

**Deprecated/outdated:**
- `log.msg()`: 已废弃，使用 `self.logger` 替代（自 Scrapy 1.x 起）

## Open Questions

1. **分片完成的精确时机**
   - What we know: 需要在一个 (keyword, date) 的所有页面爬完后标记
   - What's unclear: 对于按小时再拆分的情况，如何准确判断所有子请求都已完成
   - Recommendation: 最简方案 —— 在 parse_by_day 层级直接标记（即使部分结果因按小时拆分而在子请求中处理，也在 parse_by_day 首次响应时就标记该天"已开始"，防止重复生成请求）。更精确方案是使用引用计数追踪子请求。鉴于 coarse 粒度，推荐简单方案：直接在 `_generate_search_requests` 中按天生成，在 parse_by_day 的回调中（无论结果空、正常解析还是按小时拆分）都立即标记该分片完成。理由：如果按小时拆分的子请求失败了，下次运行时不会重试该天，但这是可接受的折中——因为子请求失败通常是临时网络问题，且 Scrapy 自带重试机制会处理。

2. **checkpoint.json 应该放在哪**
   - What we know: 需要与爬虫运行目录一致
   - What's unclear: 用户可能从不同目录运行
   - Recommendation: 放在项目根目录（scrapy.cfg 同级），并加入 .gitignore

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest >=7.0 (已安装) |
| Config file | 无独立配置文件，使用默认发现 |
| Quick run command | `python -m pytest tests/ -x -q` |
| Full suite command | `python -m pytest tests/ -v` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| RESUME-01 | checkpoint 文件读写 | unit | `python -m pytest tests/test_checkpoint.py::test_save_and_load -x` | Wave 0 |
| RESUME-02 | 启动时加载并跳过已完成分片 | unit | `python -m pytest tests/test_checkpoint.py::test_skip_completed_shards -x` | Wave 0 |
| RESUME-03 | 分片完成后立即持久化 | unit | `python -m pytest tests/test_checkpoint.py::test_immediate_persistence -x` | Wave 0 |
| RUN-01 | LOG_LEVEL 为 INFO | unit | `python -m pytest tests/test_checkpoint.py::test_log_level_info -x` | Wave 0 |
| RUN-02 | scrapy crawl search 可启动 | manual-only | 需要有效 Cookie 和网络连接 | N/A |

### Sampling Rate
- **Per task commit:** `python -m pytest tests/ -x -q`
- **Per wave merge:** `python -m pytest tests/ -v`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/test_checkpoint.py` -- 覆盖 RESUME-01, RESUME-02, RESUME-03, RUN-01
- [ ] RUN-02 为手动验证（需有效 Cookie），无法自动化

## Sources

### Primary (HIGH confidence)
- [Scrapy 2.14.2 Signals docs](https://docs.scrapy.org/en/latest/topics/signals.html) - spider_closed, item_scraped 信号 API
- [Scrapy 2.14.2 Spiders docs](https://docs.scrapy.org/en/latest/topics/spiders.html) - from_crawler, logger 用法
- 项目源码直接阅读 - search.py, settings.py, pipelines.py, middlewares.py

### Secondary (MEDIUM confidence)
- [Scrapy Signals Beginner Guide](https://dev.to/ikram_khan/scrapy-signals-the-complete-beginners-guide-make-your-spider-talk-to-you-29lf) - 实践模式参考

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - 全部使用 Python 标准库 + 已安装的 Scrapy
- Architecture: HIGH - 基于对现有代码结构的直接分析，方案简单明确
- Pitfalls: HIGH - 基于对代码流程的详细分析识别出的实际问题

**Research date:** 2026-03-20
**Valid until:** 2026-04-20 (稳定领域，30 天有效)
