#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
