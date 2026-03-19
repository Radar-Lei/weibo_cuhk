# Architecture Patterns

**Domain:** Scrapy 微博搜索爬虫扩展架构
**Researched:** 2026-03-19

## 现有架构分析

当前项目基于 dataabc/weibo-search，是一个标准 Scrapy 项目，结构如下：

```
weibo/
  settings.py      -- 所有配置硬编码（含 Cookie 明文）
  spiders/search.py -- 核心爬虫，递归细化搜索策略
  pipelines.py     -- DuplicatesPipeline + CsvPipeline
  middlewares.py   -- 空壳，未实现任何逻辑
  items.py         -- WeiboItem 数据模型
  utils/util.py    -- 日期、关键词、类型转换工具
  utils/region.py  -- 省市区域代码字典
```

### 现有问题

1. **Cookie 明文在 settings.py 第14行**，有泄露风险
2. **settings.py 第24行有中文逗号 `，`**，Python 语法错误
3. **无断点续爬**：中断后必须从头开始，对数百关键词 x 92天的任务不可接受
4. **无防封策略**：DOWNLOAD_DELAY=10 太激进，无随机抖动、无 User-Agent 轮换
5. **关键词硬编码**：settings.py 中只有一个测试关键词 `['深圳 地铁']`
6. **get_ip() 使用 requests 同步调用**：绕过 Scrapy 的下载器，无延迟保护，可能触发封禁

## 推荐架构

### 架构总览

```
                    .env
                     |
                     v
              [EnvConfigLoader]
                     |
                     v
    keywords.txt --> [settings.py] <-- checkpoint.json
                         |
         +---------------+---------------+
         |               |               |
         v               v               v
    [SearchSpider]  [Middlewares]    [Pipelines]
         |               |               |
         |          +----+----+     +----+----+
         |          |         |     |         |
         v          v         v     v         v
    start_requests  AntiBot   Retry Checkpoint CSV
    (跳过已完成)   Middleware  Mid.  Pipeline  Pipeline
                                    |
                                    v
                              checkpoint.json
```

### 组件边界

| 组件 | 职责 | 与其他组件的通信 |
|------|------|-----------------|
| **EnvConfigLoader** (settings.py 内) | 从 .env 加载 Cookie 和敏感配置 | 被所有组件通过 `settings` 读取 |
| **KeywordFileLoader** (utils/util.py 内) | 从 keywords.txt 读取关键词列表 | 被 SearchSpider 在初始化时调用 |
| **SearchSpider** (spiders/search.py) | 生成搜索请求，递归细化，解析微博 | 读取 checkpoint 跳过已完成分片；向 Pipeline 输出 Item |
| **AntiBanMiddleware** (middlewares.py) | 随机延迟、User-Agent 轮换、Cookie 注入、响应码检测 | 拦截所有 Request/Response |
| **CheckpointPipeline** (pipelines.py) | 记录已完成的 keyword+date 分片 | 写入 checkpoint.json；被 Spider 在 start_requests 时读取 |
| **CsvPipeline** (pipelines.py) | 按关键词分目录写入 CSV | 接收 Item，写文件 |
| **DuplicatesPipeline** (pipelines.py) | 微博 ID 去重 | 接收 Item，过滤重复 |

### 数据流

```
1. 启动阶段:
   .env --> settings.py (python-dotenv 加载 WEIBO_COOKIE)
   keywords.txt --> SearchSpider.keyword_list
   checkpoint.json --> SearchSpider (已完成的分片集合)

2. 请求阶段:
   SearchSpider.start_requests()
     --> 遍历 keyword x date_range
     --> 跳过 checkpoint 中已完成的 (keyword, date)
     --> 生成 Request

3. 下载阶段:
   Request --> AntiBanMiddleware.process_request()
     --> 注入 Cookie（从 settings 读取）
     --> 随机选择 User-Agent
     --> 添加随机延迟抖动 (15-20s base + 0-5s jitter)

   Response --> AntiBanMiddleware.process_response()
     --> 检测 302/403/418 (被封信号)
     --> 检测"页面不存在"等反爬页面
     --> 触发封禁时：暂停 5-10 分钟后重试

4. 解析阶段:
   Response --> SearchSpider.parse() 系列方法
     --> 解析微博数据 --> yield WeiboItem
     --> 递归细化 (天 -> 小时 -> 省 -> 市)

5. 存储阶段:
   WeiboItem --> DuplicatesPipeline (去重)
             --> CheckpointPipeline (记录完成状态)
             --> CsvPipeline (写入 CSV)
```

## 各组件详细设计

### 1. EnvConfigLoader（在 settings.py 中实现）

**做法：** 在 settings.py 顶部用 `python-dotenv` 加载 `.env` 文件。

```python
# settings.py 顶部
import os
from dotenv import load_dotenv

load_dotenv()

# Cookie 从 .env 读取
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-US;q=0.7',
}
WEIBO_COOKIE = os.getenv('WEIBO_COOKIE', '')
```

**关键点：** Cookie 不再放在 `DEFAULT_REQUEST_HEADERS` 中，而是作为独立配置项，由 AntiBanMiddleware 在每个请求中注入。这样可以支持未来的多 Cookie 轮换。

### 2. AntiBanMiddleware（在 middlewares.py 中实现）

**职责：**
- 为每个请求注入 Cookie header
- 随机选择 User-Agent
- 在 DOWNLOAD_DELAY 基础上添加随机抖动
- 检测反爬响应并处理

```python
import random
import time
import logging

class AntiBanMiddleware:
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 ...',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 ...',
        # 5-10 个常见浏览器 UA
    ]

    @classmethod
    def from_crawler(cls, crawler):
        middleware = cls()
        middleware.cookie = crawler.settings.get('WEIBO_COOKIE')
        middleware.base_delay = crawler.settings.getfloat('DOWNLOAD_DELAY', 15)
        middleware.jitter = crawler.settings.getfloat('DOWNLOAD_JITTER', 5)
        return middleware

    def process_request(self, request, spider):
        # 注入 Cookie
        request.headers['Cookie'] = self.cookie
        # 随机 User-Agent
        request.headers['User-Agent'] = random.choice(self.USER_AGENTS)
        # 随机抖动延迟
        jitter = random.uniform(0, self.jitter)
        time.sleep(jitter)
        return None

    def process_response(self, request, response, spider):
        # 检测被封信号
        if response.status in (302, 403, 418):
            spider.logger.warning(f'疑似被封，状态码: {response.status}')
            # 暂停后重试
            time.sleep(random.uniform(300, 600))
            return request.copy()
        return response
```

**注意：** `time.sleep()` 在 Scrapy 的下载器中间件中会阻塞 Twisted reactor。对于本项目来说这是可接受的，因为 CONCURRENT_REQUESTS 应该设为 1（保守策略）。如果需要非阻塞延迟，需要用 Deferred，但对于单并发爬虫不值得增加复杂度。

### 3. CheckpointPipeline + Spider 集成

**设计思路：** 使用 JSON 文件记录已完成的 `(keyword, date)` 对。Spider 在 `start_requests()` 中读取 checkpoint 跳过已完成的分片。

**checkpoint.json 格式：**
```json
{
    "completed": {
        "深圳地铁1号线": ["2025-11-01", "2025-11-02", "..."],
        "深圳地铁2号线": ["2025-11-01"]
    },
    "last_updated": "2026-03-19T10:30:00"
}
```

**CheckpointPipeline：**
```python
import json
import os
from datetime import datetime

class CheckpointPipeline:
    CHECKPOINT_FILE = 'checkpoint.json'

    def open_spider(self, spider):
        if os.path.exists(self.CHECKPOINT_FILE):
            with open(self.CHECKPOINT_FILE, 'r') as f:
                self.data = json.load(f)
        else:
            self.data = {'completed': {}}
        # 将 checkpoint 数据注入 spider，供 start_requests 使用
        spider.checkpoint = self.data.get('completed', {})

    def process_item(self, item, spider):
        keyword = item.get('keyword', '')
        date = item['weibo'].get('created_at', '')[:10]
        if keyword and date:
            if keyword not in self.data['completed']:
                self.data['completed'][keyword] = []
            if date not in self.data['completed'][keyword]:
                self.data['completed'][keyword].append(date)
        return item

    def close_spider(self, spider):
        self.data['last_updated'] = datetime.now().isoformat()
        with open(self.CHECKPOINT_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
```

**Spider 中的断点跳过逻辑：**

需要重构 `start_requests()`，将日期范围拆成逐天生成，并在生成前检查 checkpoint：

```python
def start_requests(self):
    # checkpoint 由 CheckpointPipeline.open_spider() 注入
    checkpoint = getattr(self, 'checkpoint', {})

    start_date = datetime.strptime(self.start_date, '%Y-%m-%d')
    end_date = datetime.strptime(self.end_date, '%Y-%m-%d')

    for keyword in self.keyword_list:
        current = start_date
        while current <= end_date:
            date_str = current.strftime('%Y-%m-%d')
            # 检查是否已完成
            if date_str in checkpoint.get(keyword, []):
                self.logger.info(f'跳过已完成: {keyword} {date_str}')
                current += timedelta(days=1)
                continue
            # 生成该天的请求
            # ...
            current += timedelta(days=1)
```

**重要设计决策：** checkpoint 的粒度是 `(keyword, date)`，而非 `(keyword, date, hour)` 或页码级别。原因：
- 日期粒度足够细，单个关键词单天的数据量不大（通常几十条）
- 过细的粒度会导致 checkpoint 文件膨胀
- 如果某天只爬了一半就中断，重爬该天的代价可接受（DuplicatesPipeline 会去重）

### 4. 关键词文件加载

现有的 `utils/util.py` 中已有 `get_keyword_list()` 函数，支持从文本文件读取。只需在 `settings.py` 中将 `KEYWORD_LIST` 指向文件路径即可：

```python
KEYWORD_LIST = 'keywords.txt'
```

**keywords.txt 格式：** 每行一个关键词，UTF-8 编码。

### 5. settings.py 配置调整

```python
# 防封核心配置
DOWNLOAD_DELAY = 17          # 基础延迟 17 秒
DOWNLOAD_JITTER = 5          # 随机抖动 0-5 秒（总延迟 17-22 秒）
CONCURRENT_REQUESTS = 1      # 单并发，保守策略
CONCURRENT_REQUESTS_PER_DOMAIN = 1

# 中间件启用
DOWNLOADER_MIDDLEWARES = {
    'weibo.middlewares.AntiBanMiddleware': 543,
}

# Pipeline 顺序
ITEM_PIPELINES = {
    'weibo.pipelines.DuplicatesPipeline': 300,
    'weibo.pipelines.CheckpointPipeline': 301,
    'weibo.pipelines.CsvPipeline': 302,
}

# 日志级别调高，方便调试
LOG_LEVEL = 'INFO'

# 重试配置
RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]
```

## 需要修复的已有问题

### settings.py 第24行中文逗号

```python
# 当前（错误）
}，

# 修正为
},
```

### get_ip() 同步 HTTP 调用

`search.py` 第289-301行 `get_ip()` 方法使用 `requests.get()` 进行同步 HTTP 调用，绕过了 Scrapy 的下载器和中间件：
- 不受 DOWNLOAD_DELAY 控制
- 不经过 AntiBanMiddleware（无 Cookie、无 User-Agent 轮换）
- 阻塞 Twisted reactor

**建议方案：** 将 `get_ip()` 改为 yield 一个 Scrapy Request，使其经过下载器中间件。或者在 MVP 阶段直接注释掉 IP 获取功能（项目需求中未提及需要 IP 数据），后续按需恢复。

## Patterns to Follow

### Pattern 1: Scrapy Signal 驱动的生命周期管理

**什么：** 使用 Scrapy 的 signal 系统管理爬虫生命周期事件（启动、关闭、空闲）。

**何时用：** CheckpointPipeline 的初始化和保存、爬虫结束时的统计汇报。

**原因：** Scrapy 已有成熟的 signal 机制（`spider_opened`, `spider_closed`, `spider_idle`），不要自己造轮子。Pipeline 的 `open_spider`/`close_spider` 本身就是基于 signal 的。

### Pattern 2: Meta 传递上下文

**什么：** 通过 `request.meta` 在请求链中传递 keyword、date 等上下文信息。

**何时用：** 所有需要在回调中使用的上下文数据。

**原因：** 现有代码已使用此模式（meta 传递 keyword, province 等）。在新增 checkpoint 功能时，需要在 meta 中增加 `date` 字段以便 CheckpointPipeline 知道当前处理的是哪一天的数据。

### Pattern 3: 配置分层

**什么：** `.env`（机密） > `settings.py`（项目配置） > Spider 类属性（默认值）。

**何时用：** 所有配置项。

**原因：** Cookie 等机密不入版本控制；爬取参数（日期范围、延迟）在 settings.py 中便于调整；Spider 提供合理默认值。

## Anti-Patterns to Avoid

### Anti-Pattern 1: 在 Spider 中直接用 requests 库

**什么：** `search.py` 的 `get_ip()` 直接调用 `requests.get()`。
**为什么坏：** 绕过 Scrapy 下载器，无延迟保护，无中间件处理，阻塞事件循环。
**替代：** 使用 `scrapy.Request` + callback，或暂时移除此功能。

### Anti-Pattern 2: 在中间件中用长时间 time.sleep()

**什么：** 检测到封禁后 sleep 5-10 分钟。
**为什么坏：** 阻塞整个 Twisted reactor（虽然单并发时影响小）。
**替代（可选）：** 使用 `twisted.internet.task.deferLater` 实现非阻塞等待。但对单并发爬虫，sleep 是可接受的简单方案，不需要过度工程化。

### Anti-Pattern 3: Pipeline 内频繁写文件

**什么：** 每处理一个 item 就写一次 checkpoint.json。
**为什么坏：** 大量小 IO。
**替代：** 在内存中累积，定期写入（每 N 个 item 或每 M 秒），以及在 `close_spider` 时写入。

## Scalability Considerations

| 关注点 | 当前规模 (数百关键词) | 如果扩展到数千关键词 |
|--------|----------------------|---------------------|
| checkpoint.json 大小 | 几 KB，无问题 | 几百 KB，仍可用 JSON |
| 关键词加载 | 一次性读入内存 | 一次性读入内存仍可行 |
| CSV 文件管理 | 按关键词分目录 | 目录数多但不影响功能 |
| 爬取时间 | 数百关键词 x 92天 x 17-22秒 = ~数天到数周 | 线性增长，需考虑多账号 |
| Cookie 过期 | 需要手动更新 .env | 需要多 Cookie 轮换机制 |

## 建议构建顺序

基于组件依赖关系，推荐以下构建顺序：

```
阶段 1: 基础设施修复（无依赖）
  ├── 修复 settings.py 中文逗号
  ├── 添加 python-dotenv，Cookie 迁移到 .env
  └── 关键词文件 keywords.txt 准备

阶段 2: 防封中间件（依赖阶段 1 的 .env Cookie）
  ├── AntiBanMiddleware 实现
  ├── User-Agent 轮换列表
  ├── 调整 DOWNLOAD_DELAY 和 CONCURRENT_REQUESTS
  └── 修复/移除 get_ip() 同步调用

阶段 3: 断点续爬（依赖阶段 1 的关键词文件）
  ├── CheckpointPipeline 实现
  ├── SearchSpider.start_requests() 重构（逐天生成 + 跳过）
  └── checkpoint.json 读写逻辑

阶段 4: 测试与验证
  ├── 少量关键词试运行
  ├── 模拟中断后恢复
  └── 验证防封效果
```

**顺序依据：**
- 阶段 1 是所有后续工作的前提（修复语法错误、建立安全配置基础）
- 阶段 2 优先于阶段 3，因为防封是"安全运行"的前提，没有防封就不应该大规模爬取
- 阶段 3 依赖阶段 1 的关键词文件（需要知道完整关键词列表才能做断点跳过）
- 阶段 4 必须在所有功能就绪后进行

## Sources

- 项目源码直接分析（HIGH confidence）
- Scrapy 框架的 middleware/pipeline 机制为成熟稳定的标准模式（HIGH confidence）
- python-dotenv 是 Python 项目加载 .env 的标准做法（HIGH confidence）
