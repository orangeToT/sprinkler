---
description: Stage 1 — generate N diverse personas for a new or existing batch.
---

# /sprinkle-personas

Arguments (parsed from `$ARGUMENTS`):
- `--n N` (default 10): number of personas
- `--run-id ID`: reuse existing batch; if omitted, generate new `run_id` as `YYYY-MM-DD-HHMM`
- `--dry-run`: print what would happen without calling the LLM

## Steps

1. **Resolve `run_id`:**
   - If `--run-id` provided → reuse
   - Else → generate `date '+%Y-%m-%d-%H%M'`

2. **Create output directory:**
   `mkdir -p outputs/<run-id>/logs`

3. **Snapshot configs:**
   Copy `config/*.yaml` and `.sprinkler/me.yml` into `outputs/<run-id>/config-snapshot.json`:
   ```bash
   python3 -c "
   import yaml, json
   snap = {}
   for f in ['taxonomy','rubric','reviewers','plan-constraints','creativity-nudges']:
       snap[f] = yaml.safe_load(open(f'config/{f}.yaml'))
   snap['me'] = yaml.safe_load(open('.sprinkler/me.yml'))
   json.dump(snap, open(f'outputs/<run-id>/config-snapshot.json','w'), ensure_ascii=False, indent=2)
   "
   ```

4. **Log stage start** to `outputs/<run-id>/events.jsonl`:
   ```json
   {"ts":"<ISO>","stage":1,"level":"info","event":"stage_start","run_id":"<run-id>","n":N}
   ```

5. **If `--dry-run`:** print planned N, run-id, and taxonomy bucket counts, then exit.

6. **Invoke the `persona-generator` sub-agent** with arguments `N` and `run_id`. Tee output to `outputs/<run-id>/logs/stage1.log`.

7. **Post-generation verification:**
   - Load `outputs/<run-id>/personas.json`
   - Assert `count == N` (tolerate ≤ N if partial failures logged)
   - Assert all `applied_nudges` arrays are non-empty
   - Count unique `pain_type` values → include in summary

8. **Print completion summary:**
   ```
   Stage 1 done: N personas → outputs/<run-id>/personas.json
   diversity: pain_types=K, occupations=M, first 3 titles:
     - <persona 1 text>
     - ...
   next: /sprinkle-plans --run-id <run-id>
   ```

9. **Log stage end** to events.jsonl.
