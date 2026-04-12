---
description: Stage 3 — run all Claude reviewers (and optionally Copilot reviewers) in parallel over plans.json.
---

# /sprinkle-review

Arguments:
- `--run-id ID` (default: latest batch)
- `--only reviewer-name`
- `--skip reviewer-name`
- `--models gpt-5,gemini-2.5-pro`
- `--skip-copilot` — skip all Copilot reviewers
- `--no-web-search` — disable WebSearch for market/novelty reviewers
- `--dry-run`

## Steps

1. **Resolve run-id:** latest `outputs/*/` if not given.

2. **Preflight:**
   - Require `outputs/<run-id>/plans.json` exists; if not, abort with "Run /sprinkle-plans first."
   - `mkdir -p outputs/<run-id>/reviews outputs/<run-id>/logs`

3. **Load `config/reviewers.yaml`.** Build the reviewer list:
   - Claude reviewers: from `claude_reviewers`, filtered by `--only` / `--skip`
   - Copilot reviewers: from `copilot_reviewers` unless `--skip-copilot`; filtered by `--models`
   - If `--no-web-search`, override `web_search_settings.enabled_in_batch` to false (market/novelty still run but without WebSearch).

4. **Log stage_start** to `events.jsonl`.

5. **If `--dry-run`:** print the planned reviewer list and exit.

6. **Spawn Claude reviewers in parallel** (one sub-agent instance per axis):
   - For each Claude reviewer, invoke the sub-agent named `reviewer-<axis>` with argument `run_id`
   - Use the Agent tool to spawn in parallel (one Agent call per reviewer, all in a single message)
   - Tee each sub-agent output to `outputs/<run-id>/logs/stage3-reviewer-<axis>.log`

7. **Spawn Copilot reviewers in parallel** (unless `--skip-copilot`):
   - For each entry in `copilot_reviewers` (filtered by `--models`):
     - Invoke the `copilot-broker` sub-agent with `run_id`, `model`, and a short `model_alias` derived from the name (strip `copilot-` prefix)
     - All 3 brokers run in parallel (single message, multiple Agent calls)
   - Each broker writes to `outputs/<run-id>/reviews/copilot-<alias>.jsonl`

8. **Wait for all reviewers to finish.**

9. **Verify output:**
   - Each enabled reviewer must have written `outputs/<run-id>/reviews/<reviewer>.jsonl`
   - Each JSONL must contain one line per plan
   - Missing lines → warn in summary

10. **Summary:**
    ```
    Stage 3 done: X Claude reviews + Y Copilot reviews → outputs/<run-id>/reviews/
    next: /sprinkle-aggregate --run-id <run-id>
    ```

11. **Log stage_end** to events.jsonl.
