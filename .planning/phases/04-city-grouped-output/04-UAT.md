---
status: complete
phase: 04-city-grouped-output
source: [04-01-SUMMARY.md, 04-02-SUMMARY.md]
started: 2026-03-20T04:00:00Z
updated: 2026-03-20T04:30:00Z
---

## Current Test

[testing complete]

## Tests

### 1. 深圳关键词文件独立存在
expected: 运行 `wc -l keywords_shenzhen.txt` 显示 375 行。运行 `head -5 keywords_shenzhen.txt` 可看到深圳地铁线路/站点关键词。
result: pass

### 2. 广州关键词文件独立存在
expected: 运行 `wc -l keywords_guangzhou.txt` 显示 325 行。运行 `head -5 keywords_guangzhou.txt` 可看到广州地铁线路/站点关键词。
result: pass

### 3. CITY_KEYWORDS 配置生效
expected: 运行 `grep -A3 'CITY_KEYWORDS' weibo/settings.py` 显示字典配置，包含 'shenzhen' 和 'guangzhou' 两个键，分别指向对应关键词文件。
result: pass

### 4. 爬虫 item 携带 city 字段
expected: 运行 `grep "'city'" weibo/spiders/search.py` 可看到 yield 的字典中包含 `'city': city` 字段。关键词来自哪个城市文件，item 就标记为哪个城市。
result: pass

### 5. CSV 输出按城市+月份路由
expected: 查看 `weibo/pipelines.py` 中 CsvPipeline，当 item 有 city 字段时输出到 `results/{city}/{YYYY-MM}.csv`，而非旧的 `结果文件/` 目录。
result: pass

### 6. 向后兼容：无 city 时走旧路径
expected: 查看 `weibo/pipelines.py` CsvPipeline，当 item 没有 city 字段时仍然输出到 `结果文件/{keyword}/{keyword}.csv`，不报错。
result: pass

### 7. 全部测试通过
expected: 运行 `.venv/bin/python -m pytest tests/ -v` 全部 41 个测试通过，无失败或报错。
result: pass

## Summary

total: 7
passed: 7
issues: 0
pending: 0
skipped: 0

## Gaps

[none yet]
