---
description: Interactive deep-dive on a top-ranked plan. Full web access.
---

# /sprinkle-inspect

Arguments:
- `<rank-or-plan-id>` (required): integer rank (1-based from ranking.md) OR explicit `plXXX` id
- `--run-id ID` (default: latest)

## Steps

1. **Resolve run-id** from argument or latest `outputs/*/`.

2. **Resolve plan-id:**
   - If argument is a number N, read `outputs/<run-id>/plans.json` plus aggregator output (re-run aggregate.py in-memory or parse ranking.md headings) and pick the Nth passer
   - If argument matches `pl\d+`, use it directly
   - Validate the plan exists in `plans.json`

3. **Invoke the `inspector` sub-agent** with `run_id` and `plan_id`. This is an interactive session — do not pre-issue commands.

4. **After exit**, confirm the inspection markdown was saved and commit it:
   ```bash
   git add outputs/<run-id>/inspections/<plan-id>-*.md 2>/dev/null || true
   # Note: outputs/ is gitignored. The inspection file is NOT committed by default.
   # User may opt-in to commit by running: git add -f outputs/<run-id>/inspections/
   ```
