#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="116"
SKILL_SLUG="tst-flaky-test-quarantine-repair"
REPO_URL="https://github.com/vbc-official/tst-flaky-test-quarantine-repair.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Failing Test ID" "Exact file, test name, and CI job logs or trace artifacts."
  printf '  - %s: %s\n' "Failure Frequency" "Pass/fail rate and whether it correlates with parallel workers or specific runners."
  printf '  - %s: %s\n' "CI Artifacts" "Playwright traces, screenshots, stdout/stderr, and seed values from failed runs."
  printf '  - %s: %s\n' "Issue Tracker" "Ticket link or owner assigned if temporary quarantine is needed."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Root-cause classification of the flake (timing, state leak, clock, port, or external)."
  printf '%s\n' "2. [ ] Tracked ticket if temporarily quarantined."
  printf '%s\n' "3. [ ] Permanent fix removing arbitrary sleeps and shared state."
  printf '%s\n' "4. [ ] Verified 20+ consecutive passing runs under parallel execution."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
