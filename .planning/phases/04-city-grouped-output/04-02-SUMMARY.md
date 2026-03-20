---
phase: 04-city-grouped-output
plan: 02
subsystem: pipeline
tags: [csv, routing, city-grouping, monthly-split]

requires:
  - phase: 04-city-grouped-output plan 01
    provides: "Spider yield item with city field from keyword_city_map"
provides:
  - "CsvPipeline routes items to results/{city}/{YYYY-MM}.csv"
  - "Backward-compatible legacy path for items without city"
affects: []

tech-stack:
  added: []
  patterns: ["city+month CSV routing in CsvPipeline"]

key-files:
  created:
    - tests/test_city_output.py
  modified:
    - weibo/pipelines.py

key-decisions:
  - "Used re.match for month format validation with 'unknown' fallback"
  - "Preserved legacy path for backward compatibility when city is absent"

patterns-established:
  - "City-based output routing: results/{city}/{YYYY-MM}.csv"
  - "Month extraction from created_at[:7] with validation"

requirements-completed: [OUTPUT-02, OUTPUT-03]

duration: 2min
completed: 2026-03-20
---

# Phase 04 Plan 02: CsvPipeline City+Month Routing Summary

**CsvPipeline routes CSV output to results/{city}/{YYYY-MM}.csv with month format validation and backward compatibility**

## Performance

- **Duration:** 2 min
- **Started:** 2026-03-20T03:42:33Z
- **Completed:** 2026-03-20T03:44:33Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments
- CsvPipeline routes items with city field to results/{city}/{YYYY-MM}.csv
- Backward compatibility preserved for items without city field (legacy path)
- Month format validation with 'unknown' fallback for malformed dates
- 6 tests covering city routing, month splitting, header correctness, and edge cases

## Task Commits

Each task was committed atomically:

1. **Task 1: 改造 CsvPipeline 按城市+月份路由输出** - `dfd9ce1` (feat)
2. **Task 2: 创建 Pipeline 路由逻辑测试** - `7da82f2` (test)

## Files Created/Modified
- `weibo/pipelines.py` - CsvPipeline.process_item with city+month routing logic
- `tests/test_city_output.py` - 6 tests for pipeline routing (shenzhen, guangzhou, fallback, multi-month, header, invalid date)

## Decisions Made
- Used re.match for month format validation with 'unknown' fallback for malformed created_at values
- Preserved legacy path (结果文件/{keyword}/{keyword}.csv) in else branch for backward compatibility

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Phase 04 is now complete (2/2 plans done)
- City-grouped CSV output is fully functional with tests
- Ready for production use

---
*Phase: 04-city-grouped-output*
*Completed: 2026-03-20*
