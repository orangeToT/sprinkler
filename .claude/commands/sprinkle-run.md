---
description: One-shot — run Stages 1-4 end to end.
---

# /sprinkle-run

Arguments:
- `--n N` (default 10)
- `--plans-per-persona K` (default 3)
- `--top-k K` (default 10)
- `--skip-copilot`
- `--no-web-search`
- `--dry-run`

## Steps

1. Generate a fresh `run_id`.
2. Sequentially run:
   ```
   /sprinkle-personas --n <N> --run-id <run-id>
   /sprinkle-plans --plans-per-persona <K> --run-id <run-id>
   /sprinkle-review --run-id <run-id> [--skip-copilot] [--no-web-search]
   /sprinkle-aggregate --top-k <K> --run-id <run-id>
   ```
3. On stage failure: STOP, print the failing stage + suggested recovery command (e.g. `/sprinkle-review --only reviewer-market --run-id <run-id>`), and return.
4. On success: print the Top-3 titles and a "run /sprinkle-inspect 1 to deep-dive" hint.
