---
description: Stage 4 — aggregate reviews into ranking.md and runs.jsonl metrics.
---

# /sprinkle-aggregate

Arguments:
- `--run-id ID` (default: latest)
- `--top-k K` (default 10)
- `--min-score S` (optional hard floor — plans below are dropped from ranking even if they pass gates)
- `--dry-run`

## Steps

1. **Resolve run-id** from argument or latest `outputs/*/`.

2. **Preflight:**
   - Require `outputs/<run-id>/plans.json` and at least one `reviews/*.jsonl` file.
   - Warn if fewer than 3 Claude reviewers produced output (partial coverage).

3. **Log stage_start** to `events.jsonl`.

4. **If `--dry-run`:** list plans + count of reviews per plan and exit.

5. **Invoke the `aggregator` sub-agent** with `run_id`, `top_k`, `min_score`.

6. **Read back `outputs/<run-id>/ranking.md`** and display its first 40 lines to the user plus a "see full ranking at: outputs/<run-id>/ranking.md" message.

7. **Log stage_end.**
