---
phase: 1
slug: basic-fix-keywords
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-20
---

# Phase 1 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest |
| **Config file** | none — Wave 0 installs |
| **Quick run command** | `python -c "import weibo.settings" && pytest tests/ -x -q` |
| **Full suite command** | `pytest tests/ -v` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -c "import weibo.settings" && pytest tests/ -x -q`
- **After every plan wave:** Run `pytest tests/ -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 01-01-01 | 01 | 1 | BASE-01 | unit | `python -c "import weibo.settings"` | N/A | ⬜ pending |
| 01-01-02 | 01 | 1 | BASE-02 | unit | `pytest tests/test_settings.py::test_cookie_from_env -x` | ❌ W0 | ⬜ pending |
| 01-01-03 | 01 | 1 | BASE-03 | unit | `pytest tests/test_settings.py::test_env_in_gitignore -x` | ❌ W0 | ⬜ pending |
| 01-01-04 | 01 | 1 | BASE-04 | unit | `pip install -r requirements.txt --dry-run` | N/A | ⬜ pending |
| 01-02-01 | 02 | 1 | KW-01 | unit | `pytest tests/test_keywords.py::test_shenzhen_lines -x` | ❌ W0 | ⬜ pending |
| 01-02-02 | 02 | 1 | KW-02 | unit | `pytest tests/test_keywords.py::test_shenzhen_stations -x` | ❌ W0 | ⬜ pending |
| 01-02-03 | 02 | 1 | KW-03 | unit | `pytest tests/test_keywords.py::test_guangzhou_lines -x` | ❌ W0 | ⬜ pending |
| 01-02-04 | 02 | 1 | KW-04 | unit | `pytest tests/test_keywords.py::test_guangzhou_stations -x` | ❌ W0 | ⬜ pending |
| 01-02-05 | 02 | 1 | KW-05 | unit | `pytest tests/test_keywords.py::test_keyword_format -x` | ❌ W0 | ⬜ pending |
| 01-02-06 | 02 | 1 | KW-06 | unit | `pytest tests/test_settings.py::test_keyword_list_is_file -x` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_settings.py` — stubs for BASE-01, BASE-02, BASE-03, KW-06
- [ ] `tests/test_keywords.py` — stubs for KW-01, KW-02, KW-03, KW-04, KW-05
- [ ] `pytest` — add to requirements.txt as dev dependency

*If none: "Existing infrastructure covers all phase requirements."*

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
