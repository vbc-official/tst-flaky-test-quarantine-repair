---
name: tst-flaky-test-quarantine-repair
description: >-
  Use when: CI pipelines fail intermittently on `main` or unrelated PRs, forcing developers to click 'Re-run jobs'. Restores CI trust by rapidly triaging flaky tests, quarantining offenders with tracked deadlines, diagnosing root causes (timing, state leaks, order dependence), and verifying permanent fixes. Produces: Root-cause classification of the flake (timing, state leak, clock, port, or external). | Kích hoạt khi cần: Phân loại, cách ly và sửa triệt để Flaky Test trên CI - Khôi phục độ tin cậy của CI bằng cách phân loại nhanh flaky test, cách ly có thời hạn, tìm nguyên nhân gốc về timing hoặc rò rỉ trạng thái và sửa dứt điểm..
---

# Triaging, Quarantining, and Permanently Fixing Flaky CI Tests (Phân loại, cách ly và sửa triệt để Flaky Test trên CI)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Testing, Debugging & Quality | **Repository:** `vbc-official/tst-flaky-test-quarantine-repair`
> **VI Summary:** Khôi phục độ tin cậy của CI bằng cách phân loại nhanh flaky test, cách ly có thời hạn, tìm nguyên nhân gốc về timing hoặc rò rỉ trạng thái và sửa dứt điểm.

## 1. When to Use / Khi nào kích hoạt
- CI pipelines fail intermittently on `main` or unrelated PRs, forcing developers to click 'Re-run jobs'.
- A test passes locally but fails sporadically in CI under parallel workers or slower runners.
- You need a disciplined quarantine policy so flaky tests do not permanently rot unfixed.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Never normalize re-running CI until it passes; a flaky test is a real bug in either the test or the system.
- Quarantine flaky tests out of the blocking PR gate immediately only if accompanied by a tracked issue and owner.
- Categorize every flake by root cause: async timing, shared mutable state, clock/timezone, port/file collision, or external dependency.
- A flaky test fix is not complete until it passes a repeated stress run (e.g., 20-50 consecutive runs).

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Failing Test ID** | Exact file, test name, and CI job logs or trace artifacts. |
| **Failure Frequency** | Pass/fail rate and whether it correlates with parallel workers or specific runners. |
| **CI Artifacts** | Playwright traces, screenshots, stdout/stderr, and seed values from failed runs. |
| **Issue Tracker** | Ticket link or owner assigned if temporary quarantine is needed. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Stress Gate: A repaired flaky test must pass >= 20 consecutive runs under parallel workers before closing.
- Quarantine Expiry: Quarantined tests must have a linked ticket and SLA (e.g., 7 days) or be fixed/removed.
- Zero Silent Skips: Every `.skip` or quarantine tag must reference an issue ID and reason.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Increasing test timeouts from 5s to 60s instead of fixing a broken race condition or missing await.
- [!] Bumping CI retries to 5 so flaky tests stay hidden while burning CI minutes.
- [!] Quarantining tests and never fixing them, slowly eroding suite coverage.

### Verification Checklist
- [ ] Root-cause classification of the flake (timing, state leak, clock, port, or external).
- [ ] Tracked ticket if temporarily quarantined.
- [ ] Permanent fix removing arbitrary sleeps and shared state.
- [ ] Verified 20+ consecutive passing runs under parallel execution.
