---
phase: 04-city-grouped-output
verified: 2026-03-20T12:00:00Z
status: passed
score: 12/12 must-haves verified
re_verification: false
---

# Phase 04: 城市分组输出 Verification Report

**Phase Goal:** 用户运行爬虫后，结果自动按城市和月份组织到独立目录和文件中
**Verified:** 2026-03-20
**Status:** passed
**Re-verification:** No -- initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | keywords_shenzhen.txt 包含全部深圳地铁线路和站点关键词 | VERIFIED | 377 行，首行"深圳地铁1号线"，末行"龙胜 地铁"，含 32 条线路 + 345 个站点 |
| 2 | keywords_guangzhou.txt 包含全部广州地铁线路和站点关键词 | VERIFIED | 327 行，首行"广州地铁1号线"，末行"龙潭 地铁"，含 19 条线路 + 307 个站点 |
| 3 | settings.py 包含 CITY_KEYWORDS 配置，优先于 KEYWORD_LIST | VERIFIED | settings.py 第 42-45 行有 CITY_KEYWORDS dict，Spider 第 23-36 行优先读取 |
| 4 | Spider 根据 CITY_KEYWORDS 加载关键词并建立 keyword->city 映射 | VERIFIED | search.py 第 24 行 keyword_city_map = {}，第 28-35 行遍历 city_keywords_config 构建映射 |
| 5 | Spider yield 的 item 字典包含 city 字段 | VERIFIED | search.py 第 704 行和第 708 行: yield {'weibo': ..., 'keyword': keyword, 'city': city} |
| 6 | 所有 meta 传递链均传递 city | VERIFIED | 6 个回调方法均 response.meta.get('city', '')，13 处 meta 中包含 'city': city |
| 7 | checkpoint shard key 扩展为 (city, keyword, date) 三元组 | VERIFIED | _mark_shard_complete(self, city, keyword, date) 第 104 行，_is_shard_completed 第 111 行 |
| 8 | 包含 city 字段的 item 被路由到 results/{city}/ 目录 | VERIFIED | pipelines.py 第 31 行 os.path.join('results', city)，test_csv_routes_to_shenzhen_dir 通过 |
| 9 | CSV 文件按微博发布月份命名为 {YYYY-MM}.csv | VERIFIED | pipelines.py 第 27 行 month = created_at[:7]，第 32 行 month + '.csv' |
| 10 | CSV 文件包含正确的 header 行 | VERIFIED | pipelines.py 第 45-49 行 18 列 header，test_csv_header_correct 验证通过 |
| 11 | 无 city 字段时使用旧路径（向后兼容） | VERIFIED | pipelines.py 第 33-36 行 else 分支保留旧路径，test_csv_fallback_old_path 通过 |
| 12 | 目录自动创建（exist_ok=True） | VERIFIED | pipelines.py 第 38 行 os.makedirs(base_dir, exist_ok=True) |

**Score:** 12/12 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `keywords_shenzhen.txt` | 深圳地铁关键词列表 | VERIFIED | 377 行，含"深圳地铁1号线" |
| `keywords_guangzhou.txt` | 广州地铁关键词列表 | VERIFIED | 327 行，含"广州地铁1号线" |
| `weibo/settings.py` | CITY_KEYWORDS 配置 | VERIFIED | 包含 CITY_KEYWORDS dict，shenzhen + guangzhou |
| `weibo/spiders/search.py` | 多城市关键词加载和 city 字段注入 | VERIFIED | keyword_city_map 构建 + 全链路 city 传递 |
| `weibo/pipelines.py` | CsvPipeline 按城市+月份路由 | VERIFIED | results/{city}/{YYYY-MM}.csv 路由 + 向后兼容 |
| `tests/test_city_output.py` | Pipeline 路由逻辑测试 | VERIFIED | 6 个测试覆盖路由、月份拆分、header、异常处理 |
| `tests/test_keywords.py` | 关键词文件完整性测试 | VERIFIED | 含 city 文件存在、无重叠、合并计数等测试 |
| `tests/test_settings.py` | CITY_KEYWORDS 配置测试 | VERIFIED | test_city_keywords_config + test_city_keywords_files_exist |
| `tests/test_checkpoint.py` | 三元组 checkpoint 测试 | VERIFIED | 所有测试使用 (city, keyword, date) 三元组 |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| search.py | settings.py | CITY_KEYWORDS config | WIRED | 第 23 行读取 CITY_KEYWORDS，第 26-36 行据此加载文件 |
| search.py | keywords_shenzhen.txt, keywords_guangzhou.txt | get_keyword_list(filepath) | WIRED | 第 33 行调用 util.get_keyword_list(filepath) |
| search.py parse_weibo | pipeline | yield dict with city key | WIRED | 第 704、708 行 yield 含 'city': city |
| pipelines.py CsvPipeline | results/{city}/{YYYY-MM}.csv | item['city'] + created_at[:7] | WIRED | 第 24-32 行路由逻辑完整 |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|------------|-------------|--------|----------|
| OUTPUT-01 | 04-01-PLAN | 为深圳和广州分别创建独立的关键词列表文件 | SATISFIED | keywords_shenzhen.txt (377 行) + keywords_guangzhou.txt (327 行) 已创建 |
| OUTPUT-02 | 04-02-PLAN | 爬取结果按城市分目录存放 | SATISFIED | CsvPipeline 路由到 results/shenzhen/ 和 results/guangzhou/，6 个测试验证 |
| OUTPUT-03 | 04-02-PLAN | 每个城市目录内按月份分文件 | SATISFIED | created_at[:7] 提取月份，生成 {YYYY-MM}.csv，test_different_months_create_separate_files 验证 |

No orphaned requirements found. All 3 requirements from REQUIREMENTS.md Phase 4 are covered.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| (none) | - | - | - | - |

No TODO/FIXME/placeholder/stub patterns found in any modified files.

### Human Verification Required

### 1. 端到端爬取输出验证

**Test:** 运行 `scrapy crawl search`（需有效 Cookie），爬取少量数据后检查 results/ 目录结构
**Expected:** results/shenzhen/ 和 results/guangzhou/ 各自包含 {YYYY-MM}.csv 文件，CSV 内容正确
**Why human:** 需要真实 Weibo Cookie 和网络访问，无法在 CI 中自动验证

### 2. 断点续爬兼容性验证

**Test:** 在爬取过程中中断，检查 checkpoint.json 是否包含三元组格式，重启后是否正确跳过
**Expected:** checkpoint.json 中每个条目为 [city, keyword, date] 三元组，重启后跳过已完成分片
**Why human:** 需要实际运行爬虫并模拟中断

### Gaps Summary

No gaps found. All 12 must-haves verified, all 3 requirements satisfied, all 41 tests pass, no anti-patterns detected.

---

_Verified: 2026-03-20_
_Verifier: Claude (gsd-verifier)_
