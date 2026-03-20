# 微博搜索爬虫

基于 Scrapy 的微博搜索数据采集工具，支持按城市分组、按月份拆分输出。

## 环境要求

- Python 3.8+

## 安装

```bash
git clone <仓库地址>
cd weibo

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
```

编辑 `.env`，填入微博 cookie：

```
WEIBO_COOKIE=你的cookie值
```

获取方式：浏览器登录 [weibo.com](https://weibo.com)，打开开发者工具（F12） -> Network 标签页，刷新页面，从任意请求头中复制 `cookie` 字段的完整值。

## 配置

编辑 `weibo/settings.py` 中的关键配置项：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `CITY_KEYWORDS` | 城市关键词文件映射 | 深圳、广州 |
| `START_DATE` | 搜索起始日期（yyyy-mm-dd） | `2025-11-01` |
| `END_DATE` | 搜索终止日期（yyyy-mm-dd） | `2026-01-31` |
| `DOWNLOAD_DELAY` | 请求间隔（秒），防封号 | `15` |

## 运行

```bash
scrapy crawl search
```

## 输出

结果按城市分目录、按月份分 CSV 文件输出到 `results/` 目录：

```
results/
  shenzhen/
    2025-11.csv
    2025-12.csv
    2026-01.csv
  guangzhou/
    2025-11.csv
    2025-12.csv
    2026-01.csv
```
