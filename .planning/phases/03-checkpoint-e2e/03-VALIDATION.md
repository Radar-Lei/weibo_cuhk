---
phase: 3
slug: checkpoint-e2e
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-20
---

# Phase 3 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest (already installed) |
| **Config file** | none — uses pytest default discovery |
| **Quick run command** | `python -m pytest tests/ -x -q` |
| **Full suite command** | `python -m pytest tests/ -v` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -m pytest tests/ -x -q`
- **After every plan wave:** Run `python -m pytest tests/ -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 03-01-01 | 01 | 1 | RESUME-01 | unit | `pytest tests/test_checkpoint.py::test_save_and_load -x` | ❌ W0 | ⬜ pending |
| 03-01-02 | 01 | 1 | RESUME-02 | unit | `pytest tests/test_checkpoint.py::test_skip_completed_shards -x` | ❌ W0 | ⬜ pending |
| 03-01-03 | 01 | 1 | RESUME-03 | unit | `pytest tests/test_checkpoint.py::test_immediate_persistence -x` | ❌ W0 | ⬜ pending |
| 03-01-04 | 01 | 1 | RUN-01 | unit | `pytest tests/test_checkpoint.py::test_log_level_info -x` | ❌ W0 | ⬜ pending |
| 03-01-05 | 01 | 1 | RUN-02 | manual | Requires valid Cookie + network | N/A | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_checkpoint.py` — stubs for RESUME-01, RESUME-02, RESUME-03, RUN-01

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| scrapy crawl search outputs CSV | RUN-02 | Requires valid Cookie and network | 1. Set WEIBO_COOKIE in .env 2. Run `scrapy crawl search` 3. Check CSV output in results/ |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 5s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
