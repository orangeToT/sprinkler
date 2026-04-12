---
description: One-time setup — verify config, fill me.yml interactively if missing, check Copilot CLI availability.
---

# /sprinkle-init

Verify the sprinkler environment and walk the user through filling out their personal profile.

## Steps

1. **Check config files exist:**
   - `config/taxonomy.yaml`
   - `config/rubric.yaml`
   - `config/reviewers.yaml`
   - `config/plan-constraints.yaml`
   - `config/creativity-nudges.yaml`
   Report any missing files and abort.

2. **Validate YAML parse:**
   Run `python3 -c "import yaml; [yaml.safe_load(open(f)) for f in ['config/taxonomy.yaml','config/rubric.yaml','config/reviewers.yaml','config/plan-constraints.yaml','config/creativity-nudges.yaml']]"`
   Abort on parse error.

3. **Check `.sprinkler/me.yml`:**
   - If missing → copy `me.yml.template` to `me.yml` and walk the user through filling it interactively (ask one field at a time)
   - If present → parse and display a summary of the profile for confirmation

4. **Check Copilot CLI:**
   Run in order, capturing output to `.sprinkler/setup-check.log`:
   - `copilot --version`
   - `copilot models list 2>/dev/null` (or equivalent)
   - Smoke test: `echo '[{"ok": true}]' | copilot --model gpt-5 --no-interactive` (if available)
   If `copilot` is not installed, warn the user that `--skip-copilot` will be required on every `/sprinkle-review` invocation but do NOT abort.

5. **Create output root:**
   `mkdir -p outputs .sprinkler/history`

6. **Final summary:**
   Print a checklist:
   ```
   ✅ config/*.yaml parsed
   ✅ .sprinkler/me.yml present
   ⚠  Copilot CLI: not installed (optional)
   ```
