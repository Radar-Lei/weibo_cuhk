---
phase: 04-city-grouped-output
plan: 01
subsystem: spider
tags: [scrapy, multi-city, keyword-split, checkpoint]

requires: []
provides:
  - "keywords_shenzhen.txt and keywords_guangzhou.txt city keyword files"
  - "CITY_KEYWORDS config in settings.py"
  - "keyword_city_map for keyword-to-city mapping in Spider"
  - "city field in all Spider meta chains and yielded items"
  - "(city, keyword, date) triplet checkpoint shard key"
affects: [04-02-PLAN]

tech-stack:
  added: []
  patterns:
    - "CITY_KEYWORDS dict config overriding KEYWORD_LIST"
    - "keyword_city_map class-level dict for O(1) city lookup"
    - "Triplet (city, keyword, date) checkpoint shard key"

key-files:
  created:
    - keywords_shenzhen.txt
    - keywords_guangzhou.txt
  modified:
    - weibo/settings.py
    - weibo/spiders/search.py
    - tests/test_keywords.py
    - tests/test_settings.py
    - tests/test_checkpoint.py

key-decisions:
  - "Kept keyword_list.txt for backward compatibility"
  - "Used keyword_city_map at class level for O(1) city lookup per keyword"
  - "Renamed parse_by_hour_province local variable to region_city to avoid shadowing meta city"

patterns-established:
  - "city field propagated via response.meta throughout all Spider callbacks"
  - "Items yielded with city key for downstream pipeline routing"

requirements-completed: [OUTPUT-01]

duration: 5min
completed: 2026-03-20
---

# Phase 04 Plan 01: City Keyword Split and Spider City Injection Summary

**Split keywords into per-city files, added CITY_KEYWORDS config, injected city field through entire Spider callback chain with triplet checkpoint**

## Performance

- **Duration:** 5 min
- **Started:** 2026-03-20T03:35:28Z
- **Completed:** 2026-03-20T03:40:17Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments
- Created keywords_shenzhen.txt (375 keywords) and keywords_guangzhou.txt (325 keywords) from keyword_list.txt
- Added CITY_KEYWORDS config to settings.py mapping city names to keyword files
- Rewrote Spider keyword loading to build keyword_city_map from CITY_KEYWORDS
- Propagated city through all 7 callback methods (parse, parse_by_day, parse_by_hour, parse_by_hour_province, parse_page, parse_weibo, _generate_search_requests)
- Upgraded checkpoint shard key from (keyword, date) pair to (city, keyword, date) triplet

## Task Commits

Each task was committed atomically:

1. **Task 1: Split keyword files and update settings.py** - `64fd57d` (feat)
2. **Task 2: Spider multi-city loading, city injection, triplet checkpoint** - `0bdc821` (feat)

## Files Created/Modified
- `keywords_shenzhen.txt` - Shenzhen metro lines and stations (375 keywords)
- `keywords_guangzhou.txt` - Guangzhou metro lines and stations (325 keywords)
- `weibo/settings.py` - Added CITY_KEYWORDS dict config
- `weibo/spiders/search.py` - Multi-city keyword loading, city meta propagation, triplet checkpoint
- `tests/test_keywords.py` - Updated to load from city files, added overlap/count tests
- `tests/test_settings.py` - Added CITY_KEYWORDS config validation tests
- `tests/test_checkpoint.py` - Updated all tests to triplet shard key format

## Decisions Made
- Kept keyword_list.txt for backward compatibility (KEYWORD_LIST still works as fallback)
- Used keyword_city_map at class level for O(1) city lookup
- Renamed local variable in parse_by_hour_province from city to region_city to avoid shadowing the meta city field

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Renamed shadowed variable in parse_by_hour_province**
- **Found during:** Task 2
- **Issue:** parse_by_hour_province already used `city` as a local variable for province city codes, which would shadow the meta `city` field
- **Fix:** Renamed local variable to `region_city` to avoid conflict
- **Files modified:** weibo/spiders/search.py
- **Verification:** All tests pass
- **Committed in:** 0bdc821

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Essential fix to avoid variable shadowing. No scope creep.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- city field now available in all yielded items for Pipeline routing
- Plan 04-02 can implement per-city/month CSV output directory structure

---
*Phase: 04-city-grouped-output*
*Completed: 2026-03-20*
