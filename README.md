# Triaging, Quarantining, and Permanently Fixing Flaky CI Tests (Phân loại, cách ly và sửa triệt để Flaky Test trên CI)

> **Category / Danh mục:** Testing, Debugging & Quality | **Repository:** `vbc-official/tst-flaky-test-quarantine-repair` | **License:** MIT

- **EN:** Restores CI trust by rapidly triaging flaky tests, quarantining offenders with tracked deadlines, diagnosing root causes (timing, state leaks, order dependence), and verifying permanent fixes.
- **VI:** **Phân loại, cách ly và sửa triệt để Flaky Test trên CI** - Khôi phục độ tin cậy của CI bằng cách phân loại nhanh flaky test, cách ly có thời hạn, tìm nguyên nhân gốc về timing hoặc rò rỉ trạng thái và sửa dứt điểm.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Triaging, Quarantining, and Permanently Fixing Flaky CI Tests** (**Phân loại, cách ly và sửa triệt để Flaky Test trên CI**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- CI pipelines fail intermittently on `main` or unrelated PRs, forcing developers to click 'Re-run jobs'.
- A test passes locally but fails sporadically in CI under parallel workers or slower runners.
- You need a disciplined quarantine policy so flaky tests do not permanently rot unfixed.

**Sample Prompts (EN / VI):**
- *"Use `tst-flaky-test-quarantine-repair` to execute Triaging, Quarantining, and Permanently Fixing Flaky CI Tests for my current project."*
- *"Áp dụng skill `tst-flaky-test-quarantine-repair` (Phân loại, cách ly và sửa triệt để Flaky Test trên CI) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Triaging, Quarantining, and Permanently Fixing Flaky CI Tests."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Never normalize re-running CI until it passes; a flaky test is a real bug in either the test or the system.
- Quarantine flaky tests out of the blocking PR gate immediately only if accompanied by a tracked issue and owner.
- Categorize every flake by root cause: async timing, shared mutable state, clock/timezone, port/file collision, or external dependency.
- A flaky test fix is not complete until it passes a repeated stress run (e.g., 20-50 consecutive runs).

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Failing Test ID** | Exact file, test name, and CI job logs or trace artifacts. |
| **Failure Frequency** | Pass/fail rate and whether it correlates with parallel workers or specific runners. |
| **CI Artifacts** | Playwright traces, screenshots, stdout/stderr, and seed values from failed runs. |
| **Issue Tracker** | Ticket link or owner assigned if temporary quarantine is needed. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Failing Test ID": "<Exact file, test name, and CI job logs or trace >",
  "Failure Frequency": "<Pass/fail rate and whether it correlates with pa>",
  "CI Artifacts": "<Playwright traces, screenshots, stdout/stderr, a>",
  "Issue Tracker": "<Ticket link or owner assigned if temporary quara>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Collect Failure Evidence and Classify Root Cause
  - Inspect failed CI logs, traces, and timestamps to see if the failure is a timeout, assertion race, or state pollution.
  - Check if the test failed after another specific test ran in the same worker (order dependence).

### Step 2: Reproduce Locally Under Stress
  - Run the test repeatedly (`--repeat-each=20` or shell loop) and with randomized order or constrained CPU.
  - If order-dependent, run the preceding tests in the same worker to isolate the leaking fixture.

### Step 3: Quarantine Only with Ticket and SLA (If Blocking Team)
  - If immediate root-cause fix takes longer than the team's SLA, move/tag the test into a non-blocking quarantine suite with a linked ticket.
  - Never silently delete assertions or permanently skip without a tracking ticket.

### Step 4: Apply Permanent Root-Cause Repair
  - Fix the underlying cause: replace `sleep` with condition polling/web-first assertions, isolate DB/file/port state, or freeze system clocks.
  - Remove any `test.retry` workarounds that were hiding the bug locally.

### Step 5: Verify with Stress Loop and Un-Quarantine
  - Run the repaired test 20-50 times in parallel CI-like conditions with 0 failures.
  - Restore the test to the blocking CI gate and close the flake ticket.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Stress Gate: A repaired flaky test must pass >= 20 consecutive runs under parallel workers before closing.
- Quarantine Expiry: Quarantined tests must have a linked ticket and SLA (e.g., 7 days) or be fixed/removed.
- Zero Silent Skips: Every `.skip` or quarantine tag must reference an issue ID and reason.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Increasing test timeouts from 5s to 60s instead of fixing a broken race condition or missing await.
- [!] Bumping CI retries to 5 so flaky tests stay hidden while burning CI minutes.
- [!] Quarantining tests and never fixing them, slowly eroding suite coverage.

### Verification Checklist
- [ ] Root-cause classification of the flake (timing, state leak, clock, port, or external).
- [ ] Tracked ticket if temporarily quarantined.
- [ ] Permanent fix removing arbitrary sleeps and shared state.
- [ ] Verified 20+ consecutive passing runs under parallel execution.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/tst-flaky-test-quarantine-repair.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\tst-flaky-test-quarantine-repair` (Windows) or `~/.gemini/config/plugins/tst-flaky-test-quarantine-repair` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/tst-flaky-test-quarantine-repair/` into `.agents/skills/tst-flaky-test-quarantine-repair` or `.claude/skills/tst-flaky-test-quarantine-repair`.

### Repository Layout / Cấu trúc tệp
```text
tst-flaky-test-quarantine-repair/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/tst-flaky-test-quarantine-repair/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
