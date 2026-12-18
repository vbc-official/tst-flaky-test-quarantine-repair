#!/usr/bin/env python3
"""Python runner and input validator for tst-flaky-test-quarantine-repair."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "116",
  "slug": "tst-flaky-test-quarantine-repair",
  "title": "Triaging, Quarantining, and Permanently Fixing Flaky CI Tests",
  "description": "Restores CI trust by rapidly triaging flaky tests, quarantining offenders with tracked deadlines, diagnosing root causes (timing, state leaks, order dependence), and verifying permanent fixes.",
  "category": "Testing, Debugging & Quality",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Failing Test ID",
      "detail": "Exact file, test name, and CI job logs or trace artifacts."
    },
    {
      "field": "Failure Frequency",
      "detail": "Pass/fail rate and whether it correlates with parallel workers or specific runners."
    },
    {
      "field": "CI Artifacts",
      "detail": "Playwright traces, screenshots, stdout/stderr, and seed values from failed runs."
    },
    {
      "field": "Issue Tracker",
      "detail": "Ticket link or owner assigned if temporary quarantine is needed."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Collect Failure Evidence and Classify Root Cause",
      "actions": [
        "Inspect failed CI logs, traces, and timestamps to see if the failure is a timeout, assertion race, or state pollution.",
        "Check if the test failed after another specific test ran in the same worker (order dependence)."
      ]
    },
    {
      "stepTitle": "Reproduce Locally Under Stress",
      "actions": [
        "Run the test repeatedly (`--repeat-each=20` or shell loop) and with randomized order or constrained CPU.",
        "If order-dependent, run the preceding tests in the same worker to isolate the leaking fixture."
      ]
    },
    {
      "stepTitle": "Quarantine Only with Ticket and SLA (If Blocking Team)",
      "actions": [
        "If immediate root-cause fix takes longer than the team's SLA, move/tag the test into a non-blocking quarantine suite with a linked ticket.",
        "Never silently delete assertions or permanently skip without a tracking ticket."
      ]
    },
    {
      "stepTitle": "Apply Permanent Root-Cause Repair",
      "actions": [
        "Fix the underlying cause: replace `sleep` with condition polling/web-first assertions, isolate DB/file/port state, or freeze system clocks.",
        "Remove any `test.retry` workarounds that were hiding the bug locally."
      ]
    },
    {
      "stepTitle": "Verify with Stress Loop and Un-Quarantine",
      "actions": [
        "Run the repaired test 20-50 times in parallel CI-like conditions with 0 failures.",
        "Restore the test to the blocking CI gate and close the flake ticket."
      ]
    }
  ],
  "rules": [
    "Stress Gate: A repaired flaky test must pass >= 20 consecutive runs under parallel workers before closing.",
    "Quarantine Expiry: Quarantined tests must have a linked ticket and SLA (e.g., 7 days) or be fixed/removed.",
    "Zero Silent Skips: Every `.skip` or quarantine tag must reference an issue ID and reason."
  ],
  "pitfalls": [
    "Increasing test timeouts from 5s to 60s instead of fixing a broken race condition or missing await.",
    "Bumping CI retries to 5 so flaky tests stay hidden while burning CI minutes.",
    "Quarantining tests and never fixing them, slowly eroding suite coverage."
  ],
  "checklist": [
    "Root-cause classification of the flake (timing, state leak, clock, port, or external).",
    "Tracked ticket if temporarily quarantined.",
    "Permanent fix removing arbitrary sleeps and shared state.",
    "Verified 20+ consecutive passing runs under parallel execution."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
