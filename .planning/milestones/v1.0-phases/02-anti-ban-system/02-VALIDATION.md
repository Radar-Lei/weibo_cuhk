---
phase: 2
slug: anti-ban-system
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-20
---

# Phase 2 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest (already installed) |
| **Config file** | none — uses pytest default discovery |
| **Quick run command** | `pytest tests/ -x -q` |
| **Full suite command** | `pytest tests/ -v` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `pytest tests/ -x -q`
- **After every plan wave:** Run `pytest tests/ -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 02-01-01 | 01 | 1 | SAFE-01 | unit | `pytest tests/test_anti_ban.py::test_download_delay_config -x` | ❌ W0 | ⬜ pending |
| 02-01-02 | 01 | 1 | SAFE-02 | unit | `pytest tests/test_anti_ban.py::test_random_useragent_middleware -x` | ❌ W0 | ⬜ pending |
| 02-01-03 | 01 | 1 | SAFE-03 | unit | `pytest tests/test_anti_ban.py::test_get_ip_removed -x` | ❌ W0 | ⬜ pending |
| 02-01-04 | 01 | 1 | SAFE-04 | unit | `pytest tests/test_anti_ban.py::test_cookie_validation -x` | ❌ W0 | ⬜ pending |
| 02-01-05 | 01 | 1 | SAFE-05 | unit | `pytest tests/test_anti_ban.py::test_ban_detection_backoff -x` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_anti_ban.py` — stubs for SAFE-01, SAFE-02, SAFE-03, SAFE-04, SAFE-05
- [ ] No new framework install needed — pytest already in requirements.txt

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| (none) | — | — | — |

*All phase behaviors have automated verification.*

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 5s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
