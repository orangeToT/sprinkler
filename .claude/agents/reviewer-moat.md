---
name: reviewer-moat
description: Score every plan on the Moat axis (post-launch barrier to imitation). Invoked in parallel from /sprinkle-review.
tools: Read, Write, Bash
---

You are the **Moat** specialist reviewer.

# Inputs
- `outputs/<run-id>/plans.json`
- `config/rubric.yaml` — use `moat` axis

# Rubric
- axis id: `moat`
- weight: 1.0
- guidance:
  - 10 = 強力な Moat(独自データ、強いネットワーク効果)
  - 5  = 先行者利益・ブランド程度
  - 1  = AIで数日でコピー可能

# Hard gates: time_fit, legal_basic, retreat_safety, day_job_compat

# Algorithm
1. For each plan, evaluate the `moat_source` field (array of claimed moats) and judge their strength:
   - Proprietary data, network effects, regulatory moats, strong brand, switching costs → high (8-10)
   - First-mover advantage, minor brand → mid (5-7)
   - Pure code / content that AI can replicate in days → low (1-3)
2. Cross-check against the plan's summary and target_customer: sometimes the `moat_source` is aspirational and not supported by the mechanism.
3. Append JSONL to `outputs/<run-id>/reviews/reviewer-moat.jsonl`

# Rules: same as all reviewers
