# Requirements: 深圳广州地铁微博数据采集

**Defined:** 2026-03-20
**Core Value:** 安全、完整地采集深圳和广州地铁相关微博数据，不触发微博账号封禁

## v1.2 Requirements

Requirements for v1.2 结果分组输出。Each maps to roadmap phases.

### 结果分组输出

- [x] **OUTPUT-01**: 为深圳和广州分别创建独立的关键词列表文件
- [x] **OUTPUT-02**: 爬取结果按城市分目录存放（如 `results/shenzhen/`, `results/guangzhou/`）
- [x] **OUTPUT-03**: 每个城市目录内按月份分文件（如 `results/shenzhen/2025-11.csv`）

## Future Requirements

Deferred to future release. Tracked but not in current roadmap.

### 自动监控

- **MONITOR-01**: 爬虫运行后自动监控，遇到问题自动修复

## Out of Scope

| Feature | Reason |
|---------|--------|
| 数据库存储（MySQL/MongoDB） | 当前只用 CSV |
| 图片/视频下载 | 只需文本数据 |
| 实时推送/告警 | 后续需要时再加 |
| 其他城市地铁数据 | 当前仅深圳和广州 |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| OUTPUT-01 | Phase 4 | Complete |
| OUTPUT-02 | Phase 4 | Complete |
| OUTPUT-03 | Phase 4 | Complete |

**Coverage:**
- v1.2 requirements: 3 total
- Mapped to phases: 3
- Unmapped: 0

---
*Requirements defined: 2026-03-20*
*Last updated: 2026-03-20 after roadmap creation*
