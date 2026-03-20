---
phase: 4
slug: city-grouped-output
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-20
---

# Phase 4 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 7.x |
| **Config file** | none — existing pytest setup |
| **Quick run command** | `cd /home/samuel/projects/weibo && .venv/bin/python -m pytest tests/ -x -q` |
| **Full suite command** | `cd /home/samuel/projects/weibo && .venv/bin/python -m pytest tests/ -v` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `.venv/bin/python -m pytest tests/ -x -q`
- **After every plan wave:** Run `.venv/bin/python -m pytest tests/ -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 04-01-01 | 01 | 1 | OUTPUT-01 | unit | `pytest tests/test_keywords.py -v` | ❌ W0 | ⬜ pending |
| 04-01-02 | 01 | 1 | OUTPUT-01 | unit | `pytest tests/test_settings.py -v` | ✅ | ⬜ pending |
| 04-02-01 | 02 | 1 | OUTPUT-02, OUTPUT-03 | unit | `pytest tests/test_pipelines.py -v` | ❌ W0 | ⬜ pending |
| 04-02-02 | 02 | 1 | OUTPUT-02, OUTPUT-03 | integration | `pytest tests/test_city_output.py -v` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_city_keywords.py` — stubs for OUTPUT-01 (keyword file loading, city mapping)
- [ ] `tests/test_pipelines.py` — stubs for OUTPUT-02, OUTPUT-03 (city-based CSV routing, monthly file naming)
- [ ] `tests/test_city_output.py` — integration test for end-to-end city output flow

*Existing test infrastructure (pytest) covers framework needs.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Full crawl produces city-organized output | OUTPUT-02, OUTPUT-03 | Requires live Weibo access | Run `scrapy crawl search` with test keywords, verify results/ directory structure |
| Checkpoint resume across cities | N/A | Requires interrupted crawl state | Start crawl, interrupt, restart — verify shards resume correctly |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 5s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
