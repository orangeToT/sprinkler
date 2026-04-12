---
description: Stage 2 — generate plans_per_persona business plans per persona in parallel.
---

# /sprinkle-plans

Arguments:
- `--run-id ID` (default: latest batch)
- `--plans-per-persona K` (default 3)
- `--max-parallel M` (default 10)
- `--wild-ratio R` (default 0.2)
- `--only persona-id`: restrict to a single persona
- `--dry-run`

## Steps

1. **Resolve run-id:** if not provided, pick the most recent directory under `outputs/`.

2. **Load personas:** read `outputs/<run-id>/personas.json`. Let N = len(personas).

3. **Determine plan modes:**
   Total plans = N × K. Wild count = `round(N × K × R)`. Randomly select that many plan slots and mark them wild; the rest are anchored.
   Seed calculation: use `persona_id + slot_index` hash for deterministic but varied assignment (optional — random is also fine).

4. **Log stage start** to `events.jsonl`.

5. **If `--dry-run`:** print the planned (persona → mode) assignment and exit.

6. **Spawn `plan-generator` in parallel:**
   - For each persona (filtered by `--only` if given), call the `plan-generator` sub-agent with: `persona_id`, `plans_per_persona=K`, `resource_mode` (anchored if most slots are anchored, wild if the majority is wild; if mixed, run plan-generator TWICE with different modes). Actually: because mode is per-slot, prefer to call `plan-generator` ONCE per persona and pass a list of modes for its K slots.
   - Limit concurrency to `--max-parallel`.
   - Tee each sub-agent's log to `outputs/<run-id>/logs/stage2-<persona_id>.log`.

7. **Wait for all** parallel instances to finish.

8. **Merge partials:**
   ```bash
   python3 scripts/merge_plan_partials.py outputs/<run-id>
   ```
   (See Task 15 for this script.)

9. **Summary:**
   ```
   Stage 2 done: K plans × N personas = X plans → outputs/<run-id>/plans.json
   wild plans: W, anchored plans: X-W
   next: /sprinkle-review --run-id <run-id>
   ```

10. **Log stage end.**
