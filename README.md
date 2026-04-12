# sprinkler

AI-driven business plan exploration framework. Generates, evaluates, and ranks
side-hustle business ideas via multi-model review inside Claude Code.

## Getting started

1. Run `/sprinkle-init` to configure personal profile (`.sprinkler/me.yml`)
2. Run `/sprinkle-run --n 10` for a weekend batch (generate → review → rank)
3. Run `/sprinkle-inspect 1` to deep-dive the top-ranked plan

## Design

See `docs/superpowers/specs/2026-04-12-sprinkler-design.md` for the full design.

## Layout

- `.claude/agents/` — sub-agent definitions
- `.claude/commands/` — slash commands
- `config/` — taxonomy, rubric, reviewers, constraints, creativity nudges
- `.sprinkler/` — personal profile & batch history (gitignored)
- `outputs/<run-id>/` — per-batch artifacts (gitignored)
- `scripts/` — Python helpers (e.g. aggregator)
- `tests/fixtures/` — golden fixtures for regression
