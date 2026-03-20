---
phase: quick
plan: 01
type: execute
wave: 1
depends_on: []
files_modified: [README.md]
autonomous: true
requirements: [readme]
must_haves:
  truths:
    - "用户阅读 README 后能完成环境搭建并成功运行爬虫"
  artifacts:
    - path: "README.md"
      provides: "安装与运行说明"
      min_lines: 20
  key_links: []
---

<objective>
创建简洁的 README.md，仅包含环境安装和运行说明。

Purpose: 让新用户快速上手
Output: README.md
</objective>

<execution_context>
@/home/samuel/.claude/get-shit-done/workflows/execute-plan.md
@/home/samuel/.claude/get-shit-done/templates/summary.md
</execution_context>

<context>
@weibo/settings.py
@requirements.txt
@.env.example
@scrapy.cfg
</context>

<tasks>

<task type="auto">
  <name>Task 1: 创建 README.md</name>
  <files>README.md</files>
  <action>
创建简洁的中文 README.md，包含以下几个部分：

1. **项目标题** — 微博搜索爬虫（一行描述即可）
2. **环境要求** — Python 3.8+
3. **安装步骤**:
   - 克隆仓库
   - 创建虚拟环境（可选但推荐）: `python -m venv venv && source venv/bin/activate`
   - 安装依赖: `pip install -r requirements.txt`
   - 复制环境变量: `cp .env.example .env`
   - 编辑 `.env`，填入微博 cookie（说明获取方式：浏览器登录 weibo.com 后从开发者工具复制 cookie）
4. **配置说明** — 简要说明 `weibo/settings.py` 中用户可能需要修改的关键配置项：
   - `CITY_KEYWORDS`: 城市关键词文件映射（默认已配置深圳和广州）
   - `START_DATE` / `END_DATE`: 搜索日期范围
   - `DOWNLOAD_DELAY`: 请求间隔（默认 15 秒，防封号）
5. **运行**: `scrapy crawl search`
6. **输出说明** — 结果按城市分目录、按月份分 CSV 文件输出到 `results/` 目录

风格要求：
- 使用简体中文
- 简洁明了，不写多余的废话
- 用代码块展示命令
- 不加 badge、不加 license 部分、不加贡献指南
  </action>
  <verify>
    <automated>test -f README.md && wc -l README.md | awk '{if ($1 >= 20) print "OK"; else print "FAIL"}'</automated>
  </verify>
  <done>README.md 存在，内容覆盖安装、配置、运行三个核心部分</done>
</task>

</tasks>

<verification>
- README.md 存在且内容完整
- 包含 pip install、.env 配置、scrapy crawl search 等关键命令
</verification>

<success_criteria>
新用户按照 README 步骤能完成从零到运行爬虫的全过程
</success_criteria>

<output>
After completion, create `.planning/quick/260320-ihn-readme-md/260320-ihn-SUMMARY.md`
</output>
