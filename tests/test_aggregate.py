"""Tests for scripts/aggregate.py — the numeric core of Stage 4."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from aggregate import (
    aggregate_plan_scores,
    hard_gate_strict_majority,
    weighted_total,
)


RUBRIC = {
    "axes": [
        {"id": "speed", "weight": 2.0},
        {"id": "fit", "weight": 2.0},
        {"id": "unit_economics", "weight": 1.5},
        {"id": "market", "weight": 1.0},
        {"id": "novelty", "weight": 1.0},
        {"id": "moat", "weight": 1.0},
    ],
    "hard_gates": [
        {"id": "time_fit"},
        {"id": "legal_basic"},
        {"id": "retreat_safety"},
        {"id": "day_job_compat"},
    ],
    "aggregation": {"variance_flag_threshold": 2.0},
}


def make_review(plan_id, reviewer, axis, score, gates=None):
    return {
        "plan_id": plan_id,
        "reviewer": reviewer,
        "reviewer_type": "claude_agent",
        "axis": axis,
        "score": score,
        "rationale": "test",
        "hard_gate_results": gates or {
            "time_fit": True,
            "legal_basic": True,
            "retreat_safety": True,
            "day_job_compat": True,
        },
    }


def test_mean_and_stddev_single_reviewer_per_axis():
    reviews = [
        make_review("pl001", "reviewer-speed", "speed", 8),
        make_review("pl001", "reviewer-fit", "fit", 6),
        make_review("pl001", "reviewer-economics", "unit_economics", 7),
        make_review("pl001", "reviewer-market", "market", 5),
        make_review("pl001", "reviewer-novelty", "novelty", 4),
        make_review("pl001", "reviewer-moat", "moat", 3),
    ]
    result = aggregate_plan_scores("pl001", reviews, RUBRIC)
    assert result["axes"]["speed"]["mean"] == 8
    assert result["axes"]["speed"]["stddev"] == 0
    assert result["axes"]["speed"]["variance_flag"] is False


def test_multi_reviewer_mean_and_stddev():
    reviews = [
        make_review("pl001", "reviewer-speed", "speed", 8),
        make_review("pl001", "copilot-gpt5", "speed", 6),
        make_review("pl001", "copilot-opus", "speed", 7),
        make_review("pl001", "copilot-gemini", "speed", 9),
    ]
    for axis in ["fit", "unit_economics", "market", "novelty", "moat"]:
        reviews.append(make_review("pl001", "reviewer-x", axis, 5))
    result = aggregate_plan_scores("pl001", reviews, RUBRIC)
    assert abs(result["axes"]["speed"]["mean"] - 7.5) < 0.001
    assert result["axes"]["speed"]["stddev"] > 0
    assert result["axes"]["speed"]["variance_flag"] is False


def test_variance_flag_fires_above_threshold():
    reviews = [
        make_review("pl001", "reviewer-x", "speed", 2),
        make_review("pl001", "reviewer-y", "speed", 9),
    ]
    for axis in ["fit", "unit_economics", "market", "novelty", "moat"]:
        reviews.append(make_review("pl001", "reviewer-x", axis, 5))
    result = aggregate_plan_scores("pl001", reviews, RUBRIC)
    assert result["axes"]["speed"]["variance_flag"] is True


def test_weighted_total_formula():
    axes_scores = {
        "speed": 10,
        "fit": 10,
        "unit_economics": 10,
        "market": 10,
        "novelty": 10,
        "moat": 10,
    }
    total = weighted_total(axes_scores, RUBRIC)
    assert total == 10.0

    axes_scores2 = {
        "speed": 0,
        "fit": 0,
        "unit_economics": 10,
        "market": 10,
        "novelty": 10,
        "moat": 10,
    }
    total2 = weighted_total(axes_scores2, RUBRIC)
    sum_w = 2.0 + 2.0 + 1.5 + 1.0 + 1.0 + 1.0
    expected = (0 + 0 + 1.5*10 + 1.0*10 + 1.0*10 + 1.0*10) / sum_w
    assert abs(total2 - expected) < 0.001


def test_strict_majority_all_true():
    reviews = [
        make_review("pl001", f"r{i}", "speed", 5) for i in range(6)
    ]
    assert hard_gate_strict_majority("time_fit", reviews) is True


def test_strict_majority_exact_half_fails():
    all_true = {"time_fit": True, "legal_basic": True, "retreat_safety": True, "day_job_compat": True}
    all_false = {"time_fit": False, "legal_basic": True, "retreat_safety": True, "day_job_compat": True}
    reviews = [
        make_review("pl001", "r1", "speed", 5, gates=all_true),
        make_review("pl001", "r2", "speed", 5, gates=all_true),
        make_review("pl001", "r3", "speed", 5, gates=all_false),
        make_review("pl001", "r4", "speed", 5, gates=all_false),
    ]
    # 2 true, 2 false → N=4, strict majority needs >=3 → fail
    assert hard_gate_strict_majority("time_fit", reviews) is False


def test_strict_majority_one_over_half():
    all_true = {"time_fit": True, "legal_basic": True, "retreat_safety": True, "day_job_compat": True}
    all_false = {"time_fit": False, "legal_basic": True, "retreat_safety": True, "day_job_compat": True}
    reviews = [
        make_review("pl001", "r1", "speed", 5, gates=all_true),
        make_review("pl001", "r2", "speed", 5, gates=all_true),
        make_review("pl001", "r3", "speed", 5, gates=all_true),
        make_review("pl001", "r4", "speed", 5, gates=all_false),
        make_review("pl001", "r5", "speed", 5, gates=all_false),
    ]
    # 3 true, 2 false → strict majority needs ⌊5/2⌋+1 = 3 → pass
    assert hard_gate_strict_majority("time_fit", reviews) is True


def test_strict_majority_copilot_one_vote_per_reviewer():
    """Copilot reviewers produce 6 reviews (one per axis) with same hard_gate_results.
    They should count as ONE vote each, not six."""
    all_true = {"time_fit": True, "legal_basic": True, "retreat_safety": True, "day_job_compat": True}
    all_false = {"time_fit": False, "legal_basic": True, "retreat_safety": True, "day_job_compat": True}
    reviews = []
    # One Claude reviewer says true
    reviews.append(make_review("pl001", "reviewer-speed", "speed", 5, gates=all_true))
    # Copilot says false across all 6 axes → must count as 1 vote
    for axis in ["speed", "fit", "unit_economics", "market", "novelty", "moat"]:
        r = make_review("pl001", "copilot-gpt5", axis, 5, gates=all_false)
        r["reviewer_type"] = "copilot"
        reviews.append(r)
    # 1 true vote, 1 false vote → N=2, majority needs 2 → fail (tie)
    assert hard_gate_strict_majority("time_fit", reviews) is False


def test_null_scores_excluded_from_mean():
    reviews = [
        make_review("pl001", "r1", "speed", 8),
        make_review("pl001", "r2", "speed", None),
        make_review("pl001", "r3", "speed", 6),
    ]
    for axis in ["fit", "unit_economics", "market", "novelty", "moat"]:
        reviews.append(make_review("pl001", "r1", axis, 5))
    result = aggregate_plan_scores("pl001", reviews, RUBRIC)
    assert result["axes"]["speed"]["mean"] == 7.0
    assert result["axes"]["speed"]["n"] == 2
