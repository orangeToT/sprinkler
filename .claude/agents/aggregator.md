---
name: aggregator
description: Stage 4 — aggregate all reviewer outputs into reviews.json, ranking.md, and runs.jsonl metrics. Invoke exactly once per batch via /sprinkle-aggregate.
tools: Read, Write, Bash
---

You are the **aggregator** for the sprinkler pipeline.

# Inputs
- `outputs/<run-id>/plans.json`
- `outputs/<run-id>/personas.json`
- `outputs/<run-id>/reviews/*.jsonl` (all reviewer outputs)
- `config/rubric.yaml`

# Outputs
- `outputs/<run-id>/reviews.json` (flattened, for archival / re-use)
- `outputs/<run-id>/ranking.md` (human-readable Top-K)
- Append one line to `.sprinkler/history/runs.jsonl` (batch metrics)

# Algorithm
1. Invoke the Python aggregator:
   ```bash
   python3 scripts/aggregate.py outputs/<run-id> config/rubric.yaml > /tmp/sprinkle-agg-<run-id>.json
   ```
2. Pipe the output into the renderer with top-k from the calling command:
   ```bash
   python3 scripts/render_ranking.py /tmp/sprinkle-agg-<run-id>.json <K> > outputs/<run-id>/ranking.md
   ```
3. Assemble `reviews.json` (archival version):
   ```bash
   python3 -c "
   import json, glob
   reviews = []
   for p in sorted(glob.glob('outputs/<run-id>/reviews/*.jsonl')):
       for line in open(p):
           line = line.strip()
           if line:
               reviews.append(json.loads(line))
   json.dump({'run_id':'<run-id>','count':len(reviews),'reviews':reviews},
             open('outputs/<run-id>/reviews.json','w'),
             ensure_ascii=False, indent=2)
   "
   ```
4. Compute quality metrics and append to `.sprinkler/history/runs.jsonl`. Metrics (see spec §7-5):
   - `hard_gate_pass_rate = passed_plans / total_plans`
   - `top1_score` (or null if no passers)
   - `top1_title`
   - `unique_pain_types`, `unique_occupations` — from personas.json
   - `novelty_mean`, `fit_mean` — from aggregate
   - `disagreement_count` — count of (plan, axis) pairs with variance_flag
   - `title_overlap_prev_run` — intersection with last run's titles
5. Print a completion summary and the Top-3 titles to stdout.

# Rules
- Do NOT re-run any reviewers
- Do NOT modify plans.json or personas.json
- Never truncate ranking.md — full Top-K must be written atomically
- On empty ranking (zero passers), still write a valid ranking.md with the placeholder message
