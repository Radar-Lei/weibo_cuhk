---
phase: 01-basic-fix-keywords
plan: 02
subsystem: data
tags: [metro, keywords, shenzhen, guangzhou, scrapy]

# Dependency graph
requires: []
provides:
  - "keyword_list.txt with 700 unique metro search keywords for SZ+GZ"
  - "tests/test_keywords.py validating keyword completeness and format"
affects: [02-anti-ban-stealth, 03-run-verify]

# Tech tracking
tech-stack:
  added: [pytest]
  patterns: [keyword-per-line format, station-name-plus-suffix search terms]

key-files:
  created:
    - keyword_list.txt
    - tests/test_keywords.py
  modified: []

key-decisions:
  - "Cross-city duplicate stations (8 stations sharing names between SZ and GZ) deduplicated globally to avoid identical keyword strings"
  - "11号线/12号线 station data confusion resolved by including both datasets from RESEARCH.md as planned"

patterns-established:
  - "Keyword format: line names as-is, station names with ' 地铁' suffix"
  - "Keyword file: plain text, UTF-8, one per line, empty lines as section separators"

requirements-completed: [KW-01, KW-02, KW-03, KW-04, KW-05]

# Metrics
duration: 6min
completed: 2026-03-20
---

# Phase 01 Plan 02: Keywords Summary

**keyword_list.txt with 700 unique SZ+GZ metro keywords: 31 SZ lines, 344 SZ stations, 19 GZ lines, 306 GZ stations, plus pytest validation suite**

## Performance

- **Duration:** 6 min
- **Started:** 2026-03-19T16:33:27Z
- **Completed:** 2026-03-19T16:39:36Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments
- Created keyword_list.txt covering all 16 Shenzhen metro lines (with 15 aliases) and 344 deduplicated stations
- Created keyword_list.txt covering all 19 Guangzhou metro lines and 306 deduplicated stations (8 cross-city dupes removed)
- Built comprehensive test suite verifying line completeness, station sampling, format rules, and zero duplicates

## Task Commits

Each task was committed atomically:

1. **Task 1: keyword_list.txt** - `09731bc` (feat)
2. **Task 2: test_keywords.py** - `d41ad8d` (test)

## Files Created/Modified
- `keyword_list.txt` - 700 unique metro search keywords (31 SZ lines + 344 SZ stations + 19 GZ lines + 306 GZ stations)
- `tests/test_keywords.py` - 7 tests covering KW-01 through KW-05 requirements

## Decisions Made
- Cross-city duplicate stations (体育中心, 大剧院, 石井, 莲塘, 锦龙, 新和, 中大, 塘坑) appear in both SZ and GZ raw data but produce identical keyword strings ("站名 地铁"), so deduplicated globally since the test requires unique keywords
- 11号线/12号线 confusion in research data handled by including all station data from both sources per plan guidance

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- keyword_list.txt ready for use by scrapy spider via `util.get_keyword_list()`
- settings.py KEYWORD_LIST config needs to point to 'keyword_list.txt' (covered by 01-01 plan)

---
*Phase: 01-basic-fix-keywords*
*Completed: 2026-03-20*
