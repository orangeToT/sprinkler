---
description: List past sprinkler batches with metrics.
---

# /sprinkle-list

Arguments:
- `--limit N` (default 20)

## Steps

1. Read `.sprinkler/history/runs.jsonl` (tail last N lines).
2. Render as a table:
   ```
   DATE        RUN-ID             N   PASS%  TOP1   TITLE                            OVERLAP
   2026-04-12  2026-04-12-1030   30   80%    8.42   開業医向け予約リマインダ...            0
   ```
3. Sort by date descending.
4. Also print aggregate metric trends: mean pass% over last 5 runs, novelty trend, etc.
