---
phase: 02-anti-ban-system
plan: 01
subsystem: infra
tags: [scrapy, middleware, fake-useragent, anti-ban, backoff]

requires:
  - phase: 01-basic-fix-keywords
    provides: settings.py base config with Cookie/dotenv setup
provides:
  - RandomUserAgentMiddleware for per-request UA rotation
  - BanDetectionMiddleware with exponential backoff (30->60->120->close)
  - DOWNLOAD_DELAY=15 with RANDOMIZE_DOWNLOAD_DELAY
  - DOWNLOADER_MIDDLEWARES registration
affects: [02-anti-ban-system]

tech-stack:
  added: [fake-useragent]
  patterns: [scrapy-downloader-middleware, exponential-backoff]

key-files:
  created: [tests/test_anti_ban.py]
  modified: [weibo/settings.py, weibo/middlewares.py]

key-decisions:
  - "Use fake-useragent directly instead of scrapy-fake-useragent wrapper for flexibility"
  - "Backoff via spider.download_delay modification (non-blocking) instead of time.sleep"

patterns-established:
  - "Downloader middleware pattern: process_request for request mutation, process_response for response inspection"
  - "Exponential backoff: count-based with fixed delay ladder and CloseSpider at limit"

requirements-completed: [SAFE-01, SAFE-02, SAFE-05]

duration: 3min
completed: 2026-03-20
---

# Phase 02 Plan 01: Anti-Ban Middlewares Summary

**Random UA rotation via fake-useragent + ban detection with 30s/60s/120s/close exponential backoff**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-19T16:58:58Z
- **Completed:** 2026-03-19T17:02:06Z
- **Tasks:** 1
- **Files modified:** 3

## Accomplishments
- Configured DOWNLOAD_DELAY=15 with RANDOMIZE_DOWNLOAD_DELAY for 7.5-22.5s random intervals
- Implemented RandomUserAgentMiddleware using fake-useragent with Chrome/Edge/Firefox/Safari rotation
- Implemented BanDetectionMiddleware detecting 403/429 and passport.weibo.com redirects
- Registered both middlewares in DOWNLOADER_MIDDLEWARES, disabled default UserAgentMiddleware
- All 6 tests passing (config, UA rotation, backoff, reset, login redirect)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create tests + implement settings config and two middlewares** - `6f450df` (feat)

## Files Created/Modified
- `weibo/settings.py` - Added DOWNLOAD_DELAY=15, RANDOMIZE_DOWNLOAD_DELAY, DOWNLOADER_MIDDLEWARES, RETRY config
- `weibo/middlewares.py` - Added RandomUserAgentMiddleware and BanDetectionMiddleware classes
- `tests/test_anti_ban.py` - 6 tests covering SAFE-01, SAFE-02, SAFE-05

## Decisions Made
- Used fake-useragent directly (not scrapy-fake-useragent wrapper) for more control over browser list
- Backoff uses spider.download_delay modification (non-blocking) rather than time.sleep

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Created virtualenv and installed dependencies**
- **Found during:** Task 1 (pre-implementation)
- **Issue:** No virtualenv existed; fake-useragent not installed; system Python is externally-managed
- **Fix:** Created .venv, installed requirements.txt + fake-useragent
- **Files modified:** None (runtime environment only)
- **Verification:** `from fake_useragent import UserAgent; UserAgent().random` returns valid UA string

---

**Total deviations:** 1 auto-fixed (1 blocking)
**Impact on plan:** Environment setup required for execution. No scope creep.

## Issues Encountered
None - implementation followed plan exactly.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- UA rotation and ban detection active for all requests
- Plan 02-02 can build on this middleware infrastructure (SAFE-03, SAFE-04)

---
*Phase: 02-anti-ban-system*
*Completed: 2026-03-20*
