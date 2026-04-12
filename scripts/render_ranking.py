#!/usr/bin/env python3
"""Render aggregator output to ranking.md."""

import json
import sys
from typing import Dict, List


AXIS_LABELS = [
    ("speed", "Speed"),
    ("fit", "Fit"),
    ("unit_economics", "Unit Economics"),
    ("market", "Market"),
    ("novelty", "Novelty"),
    ("moat", "Moat"),
]


def _fmt(v, digits=1):
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.{digits}f}"
    return str(v)


def render_plan(rank: int, entry: Dict) -> str:
    plan = entry["plan"]
    axes = entry["axes"]
    lines = []
    medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, "")
    lines.append(
        f"## {medal} #{rank} — {plan['id']} (total: {_fmt(entry['total'], 2)} / 10)"
    )
    lines.append(f"### {plan.get('title','(untitled)')}")
    lines.append(
        f"**Persona**: {plan.get('persona_id','?')} | **Mode**: {plan.get('resource_mode','?')} | **Type**: {plan.get('constraint_tag','?')}"
    )
    lines.append("")
    lines.append("| Axis | Mean | σ | n | Flag |")
    lines.append("|---|---|---|---|---|")
    for key, label in AXIS_LABELS:
        a = axes.get(key, {})
        flag = "⚠ 意見割れ" if a.get("variance_flag") else ""
        lines.append(
            f"| {label} | {_fmt(a.get('mean'))} | {_fmt(a.get('stddev'))} | {a.get('n','?')} | {flag} |"
        )
    lines.append("")

    gate_marks = " ".join(
        "✅" if v else "❌" for v in entry["hard_gates"].values()
    )
    lines.append(f"**Hard gates**: {gate_marks} (time_fit / legal / retreat / day_job)")
    lines.append("")
    lines.append(f"**Summary**: {plan.get('summary','')}")
    lines.append("")
    lines.append(
        f"**Target customer**: {plan.get('target_customer','')}  \n"
        f"**Value prop**: {plan.get('value_proposition','')}  \n"
        f"**Monetization**: {plan.get('monetization','')}  \n"
        f"**Initial cost**: ¥{plan.get('initial_cost_jpy','?'):,} | **Weekly hours**: {plan.get('operating_hours_weekly','?')}h | **First revenue**: {plan.get('first_revenue_weeks','?')} weeks"
    )
    risks = plan.get("key_risks", [])
    moats = plan.get("moat_source", [])
    if risks:
        lines.append(f"**Key risks**: {', '.join(risks)}")
    if moats:
        lines.append(f"**Moat source**: {', '.join(moats)}")
    lines.append("")
    lines.append("---")
    lines.append("")
    return "\n".join(lines)


def render_ranking(aggregate: Dict, top_k: int) -> str:
    header = [
        f"# Ranking — run {aggregate['run_id']}",
        "",
        f"**Total plans**: {aggregate['total_plans']} / **Passed hard gates**: {aggregate['passed_plans']} / **Top-K shown**: {min(top_k, len(aggregate['ranking']))}",
        "",
        "---",
        "",
    ]
    ranking = aggregate["ranking"][:top_k]
    if not ranking:
        header.append("_No plans passed hard gates for this run._")
        header.append("")
        return "\n".join(header)

    body = [render_plan(i + 1, entry) for i, entry in enumerate(ranking)]
    return "\n".join(header) + "\n".join(body)


def main(argv: List[str]) -> int:
    if len(argv) < 3:
        print("usage: render_ranking.py <aggregate.json> <top-k>", file=sys.stderr)
        return 1
    agg = json.load(open(argv[1]))
    k = int(argv[2])
    sys.stdout.write(render_ranking(agg, k))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
