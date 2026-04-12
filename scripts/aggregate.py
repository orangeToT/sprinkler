#!/usr/bin/env python3
"""Stage 4 aggregation helper for sprinkler.

Computes per-plan axis means/stddev, hard-gate voting (strict majority
over unique reviewers), weighted totals, and variance flags.
"""

import json
import math
import os
import sys
from collections import defaultdict
from typing import Any, Dict, List, Optional


def _unique_voters(reviews: List[Dict]) -> Dict[str, Dict[str, bool]]:
    """Return one hard_gate_results record per unique reviewer name.

    Copilot reviewers emit 6 rows per plan (one per axis) with identical
    hard_gate_results; we must count each reviewer as exactly one vote.
    """
    seen: Dict[str, Dict[str, bool]] = {}
    for r in reviews:
        name = r["reviewer"]
        if name not in seen:
            seen[name] = r["hard_gate_results"]
    return seen


def hard_gate_strict_majority(gate_id: str, reviews: List[Dict]) -> bool:
    voters = _unique_voters(reviews)
    if not voters:
        return False
    true_votes = sum(1 for g in voters.values() if g.get(gate_id, False))
    n = len(voters)
    threshold = (n // 2) + 1
    return true_votes >= threshold


def _mean_stddev(values: List[float]) -> tuple:
    if not values:
        return (None, None)
    m = sum(values) / len(values)
    if len(values) == 1:
        return (m, 0.0)
    var = sum((v - m) ** 2 for v in values) / len(values)
    return (m, math.sqrt(var))


def aggregate_plan_scores(
    plan_id: str, reviews: List[Dict], rubric: Dict
) -> Dict:
    axis_ids = [a["id"] for a in rubric["axes"]]
    var_threshold = rubric["aggregation"].get("variance_flag_threshold", 2.0)

    per_axis: Dict[str, List[float]] = defaultdict(list)
    for r in reviews:
        if r["plan_id"] != plan_id:
            continue
        axis = r["axis"]
        if axis not in axis_ids:
            continue
        score = r.get("score")
        if score is None:
            continue
        per_axis[axis].append(float(score))

    axes_result = {}
    axes_means = {}
    for axis in axis_ids:
        values = per_axis.get(axis, [])
        mean, sd = _mean_stddev(values)
        axes_result[axis] = {
            "mean": mean,
            "stddev": sd,
            "n": len(values),
            "variance_flag": bool(sd is not None and sd > var_threshold),
        }
        if mean is not None:
            axes_means[axis] = mean

    total = weighted_total(axes_means, rubric) if axes_means else None

    plan_reviews = [r for r in reviews if r["plan_id"] == plan_id]
    gate_results = {
        g["id"]: hard_gate_strict_majority(g["id"], plan_reviews)
        for g in rubric["hard_gates"]
    }

    return {
        "plan_id": plan_id,
        "axes": axes_result,
        "total": total,
        "hard_gates": gate_results,
        "passed_all_gates": all(gate_results.values()),
    }


def weighted_total(axes_scores: Dict[str, float], rubric: Dict) -> float:
    numer = 0.0
    denom = 0.0
    for axis in rubric["axes"]:
        aid = axis["id"]
        if aid in axes_scores:
            w = float(axis["weight"])
            numer += axes_scores[aid] * w
            denom += w
    return numer / denom if denom else 0.0


def load_reviews(run_dir: str) -> List[Dict]:
    reviews = []
    reviews_dir = os.path.join(run_dir, "reviews")
    if not os.path.isdir(reviews_dir):
        return reviews
    for fname in sorted(os.listdir(reviews_dir)):
        if not fname.endswith(".jsonl"):
            continue
        with open(os.path.join(reviews_dir, fname), "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    reviews.append(json.loads(line))
    return reviews


def aggregate_all(run_dir: str, rubric: Dict) -> Dict:
    with open(os.path.join(run_dir, "plans.json"), "r", encoding="utf-8") as f:
        plans_data = json.load(f)

    reviews = load_reviews(run_dir)
    plan_results = [
        aggregate_plan_scores(p["id"], reviews, rubric)
        for p in plans_data["plans"]
    ]

    plans_by_id = {p["id"]: p for p in plans_data["plans"]}
    for result in plan_results:
        result["plan"] = plans_by_id[result["plan_id"]]

    passed = [p for p in plan_results if p["passed_all_gates"]]
    passed.sort(key=lambda p: (p["total"] or 0), reverse=True)

    return {
        "run_id": plans_data["run_id"],
        "total_plans": len(plan_results),
        "passed_plans": len(passed),
        "ranking": passed,
        "all_plans": plan_results,
        "raw_reviews_count": len(reviews),
    }


def main(argv: List[str]) -> int:
    if len(argv) < 3:
        print("usage: aggregate.py <run-dir> <rubric.yaml>", file=sys.stderr)
        return 1

    import yaml
    rubric = yaml.safe_load(open(argv[2]))
    result = aggregate_all(argv[1], rubric)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
