# Phase 2: 防封体系建设 - Research

**Researched:** 2026-03-20
**Domain:** Scrapy 反封禁中间件 (请求延迟、UA 轮换、Cookie 验证、指数退避)
**Confidence:** HIGH

## Summary

Phase 2 的五个需求全部围绕 Scrapy 下载中间件 (Downloader Middleware) 和配置项展开。核心技术点：(1) Scrapy 原生 `DOWNLOAD_DELAY` + `RANDOMIZE_DOWNLOAD_DELAY` 实现请求间隔随机化；(2) `fake-useragent` 库 + 自定义中间件或 `scrapy-fake-useragent` 包实现 UA 轮换；(3) 在 spider 的 `start_requests()` 发起验证请求检测 Cookie 有效性；(4) 自定义退避中间件检测 403/429 和登录页重定向，使用 Scrapy 的 `download_slot` 机制实现非阻塞指数退避。(5) 移除 `get_ip()` 中的同步 `requests.get()` 调用。

所有实现均在 Scrapy 框架内完成，不引入额外的异步框架或浏览器自动化工具。Python 3.14 环境下 Scrapy 2.14.x 和 fake-useragent 2.2.0 均可正常工作。

**Primary recommendation:** 优先使用 Scrapy 原生配置 (DOWNLOAD_DELAY/RANDOMIZE_DOWNLOAD_DELAY)，自定义中间件仅用于 UA 轮换和退避逻辑，保持实现简洁。

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
无锁定决策 -- 纯基础设施阶段，所有实现选择由 Claude 自行决定。

### Claude's Discretion
All implementation choices are at Claude's discretion -- pure infrastructure phase

### Deferred Ideas (OUT OF SCOPE)
None
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| SAFE-01 | DOWNLOAD_DELAY 设为 15 秒，启用 RANDOMIZE_DOWNLOAD_DELAY（0.5x-1.5x 随机化） | Scrapy 原生配置，settings.py 两行设置即可 |
| SAFE-02 | 实现 User-Agent 轮换中间件，每次请求随机选取浏览器 UA | fake-useragent 2.2.0 + 自定义 RandomUserAgentMiddleware |
| SAFE-03 | 移除 get_ip() 同步请求调用，IP 字段留空 | 直接删除 get_ip() 方法，weibo["ip"] 赋空字符串 |
| SAFE-04 | 爬虫启动前验证 Cookie 有效性，失效时提示用户更新 | 在 start_requests() 中先发验证请求到 s.weibo.com，检测响应 |
| SAFE-05 | 检测 HTTP 403/429 或重定向到登录页等封禁信号，触发自动退避（30s->60s->120s->暂停） | 自定义 BanDetectionMiddleware，基于 download_delay 动态调整 |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| scrapy | >=2.12 (latest 2.14.2) | 爬虫框架 | 项目已使用，原生支持 DOWNLOAD_DELAY 和中间件架构 |
| fake-useragent | >=2.0 (latest 2.2.0) | 随机 User-Agent 生成 | requirements.txt 已包含，数据内置无需网络请求，支持 Python 3.9-3.13 |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| python-dotenv | >=1.0 | 环境变量加载 | 已安装，Cookie 从 .env 加载 |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| fake-useragent (直接使用) | scrapy-fake-useragent 1.4.4 | scrapy-fake-useragent 提供即插即用中间件，但引入额外依赖且定制性低；直接用 fake-useragent 写 ~15 行中间件更灵活 |
| 手写 UA 列表 | fake-useragent | fake-useragent 自动更新 UA 数据库，无需手动维护 |

**Installation:**
```bash
pip install fake-useragent>=2.0
```

**Note:** requirements.txt 已包含 fake-useragent。无需额外安装新包。需从 requirements.txt 中移除 `requests>=2.28`（SAFE-03 移除 get_ip 后不再需要）。

## Architecture Patterns

### 修改文件清单
```
weibo/
├── settings.py          # SAFE-01: DOWNLOAD_DELAY=15, RANDOMIZE_DOWNLOAD_DELAY=True
│                        # SAFE-02: 注册自定义中间件
├── middlewares.py        # SAFE-02: RandomUserAgentMiddleware
│                        # SAFE-05: BanDetectionMiddleware
└── spiders/
    └── search.py         # SAFE-03: 移除 get_ip() 和 requests import
                          # SAFE-04: start_requests() 增加 Cookie 验证
```

### Pattern 1: 请求间隔随机化 (SAFE-01)
**What:** Scrapy 原生 DOWNLOAD_DELAY + RANDOMIZE_DOWNLOAD_DELAY
**When to use:** 所有需要控制请求频率的场景
**Example:**
```python
# settings.py
DOWNLOAD_DELAY = 15  # 基准延迟 15 秒
RANDOMIZE_DOWNLOAD_DELAY = True  # 实际延迟在 7.5s-22.5s 之间随机
```
**Source:** [Scrapy 2.14.2 Official Documentation](https://docs.scrapy.org/en/latest/topics/settings.html)

**How it works:** Scrapy 内部对每个 download slot 维护延迟计时器。启用 RANDOMIZE_DOWNLOAD_DELAY 后，每次请求的实际延迟为 `random.uniform(0.5 * DOWNLOAD_DELAY, 1.5 * DOWNLOAD_DELAY)`。这正好满足需求中 "15s base + 0.5x-1.5x 随机化" 的要求。

### Pattern 2: User-Agent 轮换中间件 (SAFE-02)
**What:** 自定义 Downloader Middleware，使用 fake-useragent 为每个请求设置随机 UA
**When to use:** 需要模拟不同浏览器访问
**Example:**
```python
# middlewares.py
from fake_useragent import UserAgent

class RandomUserAgentMiddleware:
    def __init__(self):
        self.ua = UserAgent(browsers=["Chrome", "Edge", "Firefox", "Safari"])

    @classmethod
    def from_crawler(cls, crawler):
        return cls()

    def process_request(self, request, spider):
        request.headers['User-Agent'] = self.ua.random
```

```python
# settings.py -- 注册中间件
DOWNLOADER_MIDDLEWARES = {
    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,  # 禁用默认 UA 中间件
    'weibo.middlewares.RandomUserAgentMiddleware': 400,
    'weibo.middlewares.BanDetectionMiddleware': 540,  # 在 retry 之前
}
```

### Pattern 3: Cookie 有效性验证 (SAFE-04)
**What:** 在 start_requests() 中先发一个验证请求，检测响应是否为正常搜索页面
**When to use:** 爬虫启动时
**Example:**
```python
# spiders/search.py
def start_requests(self):
    # 先发一个验证请求
    test_url = 'https://s.weibo.com/weibo?q=test'
    yield scrapy.Request(
        url=test_url,
        callback=self._validate_cookie,
        dont_filter=True,
        errback=self._cookie_error,
    )

def _validate_cookie(self, response):
    # 微博未登录/Cookie 失效时会重定向到 passport.weibo.com
    if 'passport.weibo.com' in response.url:
        self.logger.error(
            'Cookie 已失效！请更新 .env 文件中的 WEIBO_COOKIE。'
            '当前被重定向到登录页: %s', response.url
        )
        raise CloseSpider('cookie_expired')

    # 检查是否有正常的搜索结果结构
    if not response.xpath('//div[@class="card-wrap"]') and \
       not response.xpath('//div[@class="card card-no-result s-pt20b40"]'):
        self.logger.error(
            'Cookie 可能无效，页面结构异常。请更新 .env 中的 WEIBO_COOKIE。'
        )
        raise CloseSpider('cookie_invalid')

    self.logger.info('Cookie 验证通过，开始采集...')
    # Cookie 有效，yield 实际的搜索请求
    yield from self._generate_search_requests()
```

**Key insight:** 微博搜索页 `s.weibo.com` 在 Cookie 失效时会 302 重定向到 `passport.weibo.com/sso/signin`。Scrapy 默认的 RedirectMiddleware 会自动跟随重定向，所以在 callback 中检查 `response.url` 是否包含 `passport.weibo.com` 即可判断 Cookie 是否失效。

### Pattern 4: 封禁检测与指数退避 (SAFE-05)
**What:** 自定义 Downloader Middleware，检测 403/429/登录重定向，动态调整 download delay
**When to use:** 检测到封禁信号时
**Example:**
```python
# middlewares.py
import logging
from scrapy.exceptions import CloseSpider

logger = logging.getLogger(__name__)

class BanDetectionMiddleware:
    """检测封禁信号并执行指数退避。"""

    def __init__(self, crawler):
        self.crawler = crawler
        self.ban_count = 0
        self.max_bans = 4  # 第 4 次暂停
        # 退避阶梯: 30s, 60s, 120s, 然后暂停
        self.backoff_delays = [30, 60, 120]

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler)

    def process_response(self, request, response, spider):
        # 检测封禁信号
        is_banned = False

        if response.status in (403, 429):
            is_banned = True
            logger.warning('检测到 HTTP %d，触发退避 (第 %d 次)',
                          response.status, self.ban_count + 1)

        elif 'passport.weibo.com' in response.url:
            is_banned = True
            logger.warning('检测到登录页重定向，Cookie 可能已失效，触发退避 (第 %d 次)',
                          self.ban_count + 1)

        if is_banned:
            self.ban_count += 1
            if self.ban_count > len(self.backoff_delays):
                logger.error('退避次数已达上限 (%d 次)，暂停爬虫', self.ban_count)
                raise CloseSpider('ban_detected')

            # 指数退避: 动态修改 download delay
            new_delay = self.backoff_delays[self.ban_count - 1]
            spider.download_delay = new_delay
            logger.warning('退避延迟调整为 %d 秒', new_delay)

            # 返回 response 让 Scrapy 的 RetryMiddleware 处理重试
            # 设置 response.status 为需要重试的状态码
            return response
        else:
            # 请求成功，重置退避计数
            if self.ban_count > 0:
                self.ban_count = 0
                spider.download_delay = self.crawler.settings.getfloat('DOWNLOAD_DELAY', 15)
                logger.info('封禁信号消失，延迟恢复为 %d 秒', spider.download_delay)

        return response
```

**Critical:** 绝对不能在 Scrapy 中间件里使用 `time.sleep()` -- 这会阻塞 Twisted reactor，导致整个爬虫挂起。正确的做法是修改 `spider.download_delay` 属性，Scrapy 下载器会自动按新延迟调度后续请求。

### Pattern 5: 移除同步 HTTP 调用 (SAFE-03)
**What:** 删除 `get_ip()` 方法及其对 `requests` 库的依赖
**When to use:** 直接修改
**Example:**
```python
# search.py -- 移除:
# import requests  (删除此行)
# def get_ip(self, bid):  (删除整个方法)
# weibo["ip"] = self.get_ip(bid)  (改为下面)
weibo["ip"] = ""
```

### Anti-Patterns to Avoid
- **time.sleep() in middleware:** 阻塞 Twisted reactor，导致所有并发请求停滞。使用 `spider.download_delay` 或 `download_slot` 机制替代。
- **同步 HTTP 请求 (requests.get) in spider:** 阻塞事件循环。如需额外 HTTP 请求，使用 `scrapy.Request` yield 异步请求。
- **硬编码 UA 字符串列表:** 浏览器版本更新频繁，硬编码列表很快过时。使用 fake-useragent 自动获取真实 UA 数据。
- **在中间件中直接 raise CloseSpider 而不记日志:** 用户无法知道爬虫为何停止。封禁退避时必须给出明确的日志信息。

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| 请求间隔随机化 | 自定义 random.uniform 延迟 | Scrapy DOWNLOAD_DELAY + RANDOMIZE_DOWNLOAD_DELAY | Scrapy 原生实现，per-slot 级别控制，零代码 |
| User-Agent 数据库 | 手写 UA 列表 | fake-useragent 2.2.0 | 内置真实浏览器 UA 数据库，自动更新 |
| HTTP 重试机制 | 自定义重试逻辑 | Scrapy RetryMiddleware + 自定义退避 | Scrapy 内置重试已处理 500/502/503/504/408，只需扩展 403/429 |

**Key insight:** Scrapy 框架已经内置了延迟、重试、重定向处理。Phase 2 的大部分工作是配置 + 薄中间件层，而非从头构建。

## Common Pitfalls

### Pitfall 1: COOKIES_ENABLED=False 与 Cookie 传递
**What goes wrong:** 项目 settings.py 中 `COOKIES_ENABLED = False`，Cookie 通过 `DEFAULT_REQUEST_HEADERS` 的 `cookie` 字段传递。这意味着 Scrapy 的 CookiesMiddleware 不会自动管理 Cookie。
**Why it happens:** 原项目设计如此，手动管理 Cookie。
**How to avoid:** 不要启用 COOKIES_ENABLED，否则会与 DEFAULT_REQUEST_HEADERS 中的 cookie 冲突。Cookie 验证逻辑只需检查响应即可。
**Warning signs:** 如果看到 "Cookie 冲突" 或登录页重定向增多。

### Pitfall 2: spider.download_delay 动态修改范围
**What goes wrong:** 修改 `spider.download_delay` 只影响该 spider 的默认 download slot 延迟。
**Why it happens:** Scrapy 的延迟是 per-slot 的，`RANDOMIZE_DOWNLOAD_DELAY` 仍会基于新值随机化。
**How to avoid:** 退避期间 `RANDOMIZE_DOWNLOAD_DELAY` 仍然生效（0.5x-1.5x），30 秒退避实际为 15-45 秒。如果需要精确退避，在退避期间可以考虑将 `CONCURRENT_REQUESTS` 设为 1。
**Warning signs:** 退避延迟不符合预期。

### Pitfall 3: fake-useragent 与 Python 3.14 兼容性
**What goes wrong:** fake-useragent 2.2.0 官方支持 Python 3.9-3.13，项目使用 Python 3.14。
**Why it happens:** Python 3.14 发布较新，库可能未正式测试。
**How to avoid:** fake-useragent 是纯 Python 库，无 C 扩展，大概率在 3.14 下正常工作。实现时先写一个简单测试验证 `UserAgent().random` 能正常返回字符串。如果失败，回退到内置 UA 列表。
**Warning signs:** ImportError 或 UserAgent() 构造函数报错。

### Pitfall 4: 微博 302 重定向检测
**What goes wrong:** Scrapy 默认 RedirectMiddleware 会自动跟随 302 重定向，到达 callback 时 response.url 已经是最终 URL。
**Why it happens:** Scrapy 默认行为。
**How to avoid:** 这对我们来说是优势 -- 直接检查 `response.url` 是否包含 `passport.weibo.com`。也可以检查 `response.meta.get('redirect_urls', [])` 获取重定向链。
**Warning signs:** 如果误将登录页内容当作正常搜索结果解析。

### Pitfall 5: RETRY_HTTP_CODES 默认不含 403
**What goes wrong:** Scrapy 默认的 RETRY_HTTP_CODES 包含 `[500, 502, 503, 504, 522, 524, 408, 429]`，不含 403。
**Why it happens:** 403 通常表示永久禁止，而非临时故障。
**How to avoid:** 在 BanDetectionMiddleware 中处理 403，不要简单地把 403 加入 RETRY_HTTP_CODES（因为需要退避而非立即重试）。

## Code Examples

### 完整 settings.py 中间件配置
```python
# settings.py 需要添加/修改的配置

DOWNLOAD_DELAY = 15
RANDOMIZE_DOWNLOAD_DELAY = True

DOWNLOADER_MIDDLEWARES = {
    # 禁用默认 UserAgent 中间件
    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
    # 自定义 UA 轮换
    'weibo.middlewares.RandomUserAgentMiddleware': 400,
    # 封禁检测与退避 (在 RetryMiddleware 550 之前)
    'weibo.middlewares.BanDetectionMiddleware': 540,
}

# 让 RetryMiddleware 处理 429 (默认已包含)，403 由 BanDetectionMiddleware 处理
RETRY_HTTP_CODES = [500, 502, 503, 504, 522, 524, 408, 429]
RETRY_TIMES = 3
```

### Cookie 验证 + 搜索请求分离
```python
# search.py -- start_requests 改造示意
def start_requests(self):
    # SAFE-04: 先验证 Cookie
    cookie = self.settings.get('DEFAULT_REQUEST_HEADERS', {}).get('cookie', '')
    if not cookie:
        self.logger.error('WEIBO_COOKIE 未设置！请在 .env 文件中配置。')
        return

    test_url = 'https://s.weibo.com/weibo?q=test&typeall=1&suball=1&timescope=custom:2025-01-01-0:2025-01-02-0&page=1'
    yield scrapy.Request(
        url=test_url,
        callback=self._validate_cookie,
        dont_filter=True,
    )

def _validate_cookie(self, response):
    if 'passport.weibo.com' in response.url:
        self.logger.error(
            '\n\n!!! Cookie 已失效 !!!\n'
            '请更新 .env 文件中的 WEIBO_COOKIE 值。\n'
            '获取方式: 浏览器登录 weibo.com -> F12 -> Network -> 复制 Cookie\n'
        )
        raise CloseSpider('cookie_expired')

    self.logger.info('Cookie 验证通过')
    yield from self._generate_search_requests()

def _generate_search_requests(self):
    """原 start_requests() 的搜索请求生成逻辑移至此处。"""
    start_date = datetime.strptime(self.start_date, '%Y-%m-%d')
    end_date = datetime.strptime(self.end_date, '%Y-%m-%d') + timedelta(days=1)
    # ... 原有搜索 URL 生成逻辑 ...
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| 固定 UA 字符串 | fake-useragent 随机 UA | fake-useragent 2.0 (2024-12) | UA 数据内置，无需依赖外部 API |
| requests 同步调用 | Scrapy 异步请求 | 项目初始即应使用 | 消除 reactor 阻塞风险 |
| 固定延迟 | RANDOMIZE_DOWNLOAD_DELAY | Scrapy 原生 | 降低被检测为爬虫的概率 |
| DOWNLOAD_DELAY=10 | DOWNLOAD_DELAY=15 | Phase 2 | 更保守的请求频率，减少封禁风险 |

## Open Questions

1. **fake-useragent 2.2.0 在 Python 3.14 下的兼容性**
   - What we know: 官方支持 3.9-3.13，纯 Python 库
   - What's unclear: 是否有 3.14 breaking changes 影响
   - Recommendation: 实现时先运行 `from fake_useragent import UserAgent; print(UserAgent().random)` 验证。如果失败，回退到内置 UA 列表。

2. **退避后恢复延迟时机**
   - What we know: 成功请求后重置 ban_count 和 delay
   - What's unclear: 是否应该渐进恢复（120s->60s->30s->15s）而非直接恢复
   - Recommendation: 简单实现先直接恢复，如果观察到频繁触发退避再优化

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest >= 7.0 (已安装) |
| Config file | 无独立配置文件，使用 pytest 默认发现 |
| Quick run command | `pytest tests/ -x -q` |
| Full suite command | `pytest tests/ -v` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| SAFE-01 | DOWNLOAD_DELAY=15 且 RANDOMIZE_DOWNLOAD_DELAY=True | unit | `pytest tests/test_anti_ban.py::test_download_delay_config -x` | Wave 0 |
| SAFE-02 | 每次请求 UA 不同，不使用固定 UA | unit | `pytest tests/test_anti_ban.py::test_random_useragent_middleware -x` | Wave 0 |
| SAFE-03 | get_ip() 已移除，无 requests import | unit | `pytest tests/test_anti_ban.py::test_get_ip_removed -x` | Wave 0 |
| SAFE-04 | Cookie 为空或失效时给出明确提示 | unit | `pytest tests/test_anti_ban.py::test_cookie_validation -x` | Wave 0 |
| SAFE-05 | 403/429 触发退避，延迟逐步增加 | unit | `pytest tests/test_anti_ban.py::test_ban_detection_backoff -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/ -x -q`
- **Per wave merge:** `pytest tests/ -v`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/test_anti_ban.py` -- 覆盖 SAFE-01 ~ SAFE-05 的所有测试
- [ ] 无需新框架安装，pytest 已在 requirements.txt 中

## Sources

### Primary (HIGH confidence)
- [Scrapy 2.14.2 Official Settings Documentation](https://docs.scrapy.org/en/latest/topics/settings.html) - DOWNLOAD_DELAY, RANDOMIZE_DOWNLOAD_DELAY, DOWNLOADER_MIDDLEWARES, RETRY_HTTP_CODES
- [Scrapy 2.14.1 Downloader Middleware Documentation](https://docs.scrapy.org/en/latest/topics/downloader-middleware.html) - 中间件架构，process_request/process_response 生命周期
- [Scrapy 2.14.1 RetryMiddleware Source](https://docs.scrapy.org/en/latest/_modules/scrapy/downloadermiddlewares/retry.html) - 重试机制内部实现
- [fake-useragent PyPI](https://pypi.org/project/fake-useragent/) - 版本 2.2.0, Python 3.9-3.13 支持
- [fake-useragent GitHub](https://github.com/fake-useragent/fake-useragent) - API 用法，浏览器过滤

### Secondary (MEDIUM confidence)
- [ScrapeOps Scrapy Delay Guide](https://scrapeops.io/python-scrapy-playbook/scrapy-delay-between-requests/) - DOWNLOAD_DELAY 实践用法
- [Scrapy Middlewares Practical Guide (DEV, Dec 2025)](https://dev.to/ikram_khan/scrapy-middlewares-a-practical-guide-for-beginners-with-real-world-examples-318l) - 中间件模式
- [The Web Scraping Club - Exponential Backoff](https://substack.thewebscraping.club/p/rate-limit-scraping-exponential-backoff) - 退避策略

### Tertiary (LOW confidence)
- 微博登录重定向 URL 特征 (passport.weibo.com/sso/signin) -- 基于社区经验，实际行为需验证

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Scrapy 原生配置 + fake-useragent 均为成熟方案，官方文档充分
- Architecture: HIGH - 基于 Scrapy 标准中间件架构，模式成熟
- Pitfalls: HIGH - time.sleep 阻塞、Cookie 管理等为已知问题
- Cookie 验证: MEDIUM - 微博重定向检测依赖 passport.weibo.com URL 特征，可能随微博改版变化

**Research date:** 2026-03-20
**Valid until:** 2026-04-20 (Scrapy 稳定，fake-useragent 稳定)
