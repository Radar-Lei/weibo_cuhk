# Technology Stack

**Project:** 深圳广州地铁微博数据采集 (Weibo Metro Data Scraper)
**Researched:** 2026-03-19

## Current Codebase Baseline

项目基于 [dataabc/weibo-search](https://github.com/dataabc/weibo-search) 开源项目，当前技术状态：

| 组件 | 当前状态 | 问题 |
|------|---------|------|
| Scrapy | 未安装（requirements.txt 中未列出） | 需要明确版本锁定 |
| Python | 3.14.2 | Scrapy 2.14.x 支持，但需确认 Twisted 兼容性 |
| Cookie 管理 | 硬编码在 settings.py | 安全隐患，已暴露在版本控制 |
| 防封策略 | DOWNLOAD_DELAY=10，无随机化 | 不够保守，无 User-Agent 轮换 |
| 断点续爬 | 无 | 数百关键词 x 92天，中断后需从头开始 |
| 依赖管理 | 仅 Pillow>=8.1.1 | 严重不完整 |

## Recommended Stack

### Core Framework

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| Scrapy | 2.14.2 | 爬虫框架 | 项目已基于此框架构建，2.14.2 是最新稳定版，修复了安全漏洞（CVE-2025-6176），支持 Python 3.14 | HIGH |
| Twisted | <=25.5.0 | Scrapy 异步引擎依赖 | Scrapy 2.14.2 明确限制最大 Twisted 版本为 25.5.0，超过会出问题 | HIGH |

**注意：** Scrapy 2.14.x 已移除 Python 3.9 支持，要求 Python >= 3.10。当前项目使用 Python 3.14.2，完全兼容。

### Configuration & Environment

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| python-dotenv | 1.2.2 | .env 文件加载 | 行业标准的 .env 管理库，支持 Python 3.14，在 settings.py 中 `load_dotenv()` 一行即可集成 | HIGH |

**集成方式：** 在 `settings.py` 顶部添加：

```python
import os
from dotenv import load_dotenv

load_dotenv()

# Cookie 从环境变量读取
WEIBO_COOKIE = os.getenv('WEIBO_COOKIE', '')
```

不要用 `decouple` 或 `environs` -- python-dotenv 最轻量，无多余抽象，Scrapy settings 模块本身就是 Python 文件，直接用 `os.getenv()` 最自然。

### Anti-Ban (防封策略)

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| scrapy-impersonate | 1.6.3 | TLS 指纹伪装 + 浏览器模拟 | 微博检测 TLS 指纹，此库用 curl_cffi 模拟真实浏览器 TLS 签名，支持 Chrome/Edge/Safari | MEDIUM |
| Scrapy AutoThrottle | 内置 | 自适应限速 | Scrapy 自带，基于服务端响应时间动态调整延迟，比固定延迟更智能 | HIGH |

**不推荐使用的方案：**

| 方案 | 为什么不用 |
|------|-----------|
| scrapy-rotating-proxies | 项目只有单个微博账号，IP代理池对单cookie场景收益有限，且增加维护复杂度和成本 |
| scrapy-playwright / selenium | 微博搜索页是服务端渲染 HTML，无需执行 JS，headless 浏览器是过度设计 |
| Scrapling（替代框架） | 项目已有完整的 Scrapy 爬虫代码，迁移成本远大于收益 |
| fake-useragent | scrapy-impersonate 已内置 RandomBrowserMiddleware，自动轮换 UA 和 TLS 指纹，无需额外库 |

### Anti-Ban 配置建议

```python
# settings.py 防封配置

# 1. TLS 指纹伪装
DOWNLOAD_HANDLERS = {
    "http": "scrapy_impersonate.ImpersonateDownloadHandler",
    "https": "scrapy_impersonate.ImpersonateDownloadHandler",
}
DOWNLOADER_MIDDLEWARES = {
    "scrapy_impersonate.RandomBrowserMiddleware": 1000,
}

# 2. 延迟策略：15-20秒基础延迟 + 随机抖动
DOWNLOAD_DELAY = 17  # 基础延迟 (秒)
RANDOMIZE_DOWNLOAD_DELAY = True  # 实际延迟在 0.5*17 到 1.5*17 之间随机

# 3. AutoThrottle 自适应限速
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 15
AUTOTHROTTLE_MAX_DELAY = 30
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0  # 同时只发一个请求

# 4. 并发控制
CONCURRENT_REQUESTS = 1
CONCURRENT_REQUESTS_PER_DOMAIN = 1
```

**关键经验（来自微博爬虫社区）：**

- 微博识别的核心是 IP，不是账号。同一 IP 换账号无用。
- 单 IP + 单 cookie 场景下，降低请求频率是最有效的防封手段。
- 一个 IP 不要用多个不同的 User-Agent，会暴露爬虫身份。scrapy-impersonate 的 RandomBrowserMiddleware 需配置为固定一个浏览器类型（如只用 chrome），而非随机切换不同浏览器。
- DOWNLOAD_DELAY >= 5 秒是微博爬虫社区的经验底线，项目要求 15-20 秒更保守安全。

### Resume & Checkpoint (断点续爬)

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| Scrapy JOBDIR | 内置 | 内置暂停/恢复 | Scrapy 原生支持，通过 `JOBDIR` 设置持久化调度器和去重过滤器状态 | MEDIUM |
| 自定义 checkpoint 文件 | 自行实现 | 关键词+日期级别的进度追踪 | JOBDIR 只追踪 URL 级别，对"关键词x日期"粒度的跳过需要自定义进度文件 | HIGH |

**断点续爬方案设计：**

Scrapy 的 JOBDIR 机制有已知限制：
1. 必须优雅关闭（Ctrl+C 一次），强制关闭会丢失状态
2. 不支持 `start_urls` 级别的跳过（重启时会重新生成所有起始请求）

因此建议 **双层方案**：

```
第一层：自定义进度文件（progress.json）
- 记录已完成的 (keyword, date) 组合
- start_requests() 中跳过已完成的组合
- 每条数据写入 CSV 后更新进度

第二层：Scrapy JOBDIR
- 作为 URL 级别的补充去重
- 防止页面级别的重复请求
```

```python
# 启动命令
scrapy crawl search -s JOBDIR=crawls/metro-search-001
```

不需要 Redis / RabbitMQ 等外部队列 -- 项目是单机单进程运行，文件级别的 checkpoint 完全够用。

### Data Output

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| Python csv (标准库) | 内置 | CSV 输出 | 项目已使用 CsvPipeline，无需额外依赖 | HIGH |

已有的 CsvPipeline 基本满足需求，需要增强的部分：
- 按关键词分目录存储（已有）
- 增加 CSV 写入后的 checkpoint 更新逻辑

### Supporting Libraries

| Library | Version | Purpose | When to Use | Confidence |
|---------|---------|---------|-------------|------------|
| curl_cffi | >=0.7.0 | scrapy-impersonate 的底层依赖 | scrapy-impersonate 自动安装 | HIGH |
| Pillow | >=8.1.1 | 图片处理（已在 requirements.txt） | 当前项目不下载图片，但保留不影响 | LOW（可移除） |

## Alternatives Considered

| Category | Recommended | Alternative | Why Not |
|----------|-------------|-------------|---------|
| .env 管理 | python-dotenv | python-decouple | decouple 多了一层类型转换抽象，Scrapy settings 已是 Python 文件，直接 os.getenv 更直观 |
| TLS 伪装 | scrapy-impersonate | scrapy-fingerprint | scrapy-fingerprint 活跃度低，scrapy-impersonate 维护更频繁（2026年2月仍有更新） |
| 断点续爬 | 自定义 progress.json + JOBDIR | scrapy-deltafetch | deltafetch 基于数据库记录已爬 URL，对"关键词x日期"维度的跳过不够灵活 |
| 防封限速 | AutoThrottle + 固定高延迟 | scrapy-rotating-proxies | 单账号场景代理池收益不大，引入成本和维护负担 |
| 爬虫框架 | Scrapy (保持现有) | Scrapling | 项目已有完整 Scrapy 代码，Scrapling 虽有更好的 checkpoint，但迁移成本过高 |
| 请求重试 | Scrapy RetryMiddleware (内置) | 自定义重试 | 内置中间件已处理 500/502/503/408 等，够用 |

## Installation

```bash
# Core dependencies
pip install scrapy==2.14.2 python-dotenv==1.2.2 scrapy-impersonate==1.6.3

# Lock Twisted version (Scrapy 2.14.2 requirement)
pip install "twisted<=25.5.0"

# Remove unnecessary dependency (optional)
# Pillow is not needed since we don't download images
```

**requirements.txt 应更新为：**

```
scrapy==2.14.2
twisted<=25.5.0
python-dotenv==1.2.2
scrapy-impersonate==1.6.3
```

## Python Version Compatibility Note

项目运行在 Python 3.14.2 上。这是一个较新的 Python 版本，需要注意：

- Scrapy 2.14.2: 官方支持 Python 3.10+ (HIGH confidence)
- python-dotenv 1.2.2: 明确支持 Python 3.14 (HIGH confidence)
- scrapy-impersonate 1.6.3: 基于 curl_cffi，需验证 Python 3.14 兼容性 (MEDIUM confidence -- 需实际安装测试)
- Twisted <=25.5.0: Scrapy 明确要求此版本上限 (HIGH confidence)

**建议：** 在正式开发前先运行 `pip install` 确认所有包在 Python 3.14.2 下能正常安装。

## Sources

- [Scrapy 2.14.2 Release Notes](https://docs.scrapy.org/en/latest/news.html) -- Scrapy 版本信息和兼容性 (HIGH confidence)
- [Scrapy Jobs: Pausing and Resuming Crawls](https://docs.scrapy.org/en/latest/topics/jobs.html) -- JOBDIR 断点续爬机制 (HIGH confidence)
- [scrapy-impersonate GitHub](https://github.com/jxlil/scrapy-impersonate) -- TLS 指纹伪装库 (HIGH confidence)
- [scrapy-impersonate PyPI](https://pypi.org/project/scrapy-impersonate/) -- 版本历史 (HIGH confidence)
- [python-dotenv PyPI](https://pypi.org/project/python-dotenv/) -- 版本和兼容性 (HIGH confidence)
- [Scrapy Settings Documentation](https://docs.scrapy.org/en/latest/topics/settings.html) -- 配置参考 (HIGH confidence)
- [微博爬虫防封经验 (CSDN)](https://blog.csdn.net/u012842255/article/details/69942569) -- 微博反爬经验 (MEDIUM confidence)
- [dataabc/weibo-crawler Issues #226](https://github.com/dataabc/weibo-crawler/issues/226) -- 微博封禁讨论 (MEDIUM confidence)
- [ZenRows: Scrapy Impersonate Tutorial](https://www.zenrows.com/blog/scrapy-impersonate) -- scrapy-impersonate 使用指南 (MEDIUM confidence)
