import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from fixture_test import check_reviews_against_expected


def test_all_within_tolerance():
    expected = {
        "tolerance": 2,
        "expected": [
            {"plan_id": "pl001", "reviewer": "reviewer-speed", "score_range": [6, 9]},
        ]
    }
    reviews = [{"plan_id": "pl001", "reviewer": "reviewer-speed", "axis": "speed", "score": 7}]
    result = check_reviews_against_expected(reviews, expected)
    assert result["passed"] is True
    assert result["failures"] == []


def test_score_below_range_fails():
    expected = {
        "tolerance": 2,
        "expected": [
            {"plan_id": "pl001", "reviewer": "reviewer-speed", "score_range": [6, 9]},
        ]
    }
    reviews = [{"plan_id": "pl001", "reviewer": "reviewer-speed", "axis": "speed", "score": 3}]
    result = check_reviews_against_expected(reviews, expected)
    assert result["passed"] is False
    assert len(result["failures"]) == 1


def test_tolerance_allows_small_overshoot():
    expected = {
        "tolerance": 2,
        "expected": [
            {"plan_id": "pl001", "reviewer": "reviewer-speed", "score_range": [6, 9]},
        ]
    }
    reviews = [{"plan_id": "pl001", "reviewer": "reviewer-speed", "axis": "speed", "score": 10}]
    result = check_reviews_against_expected(reviews, expected)
    assert result["passed"] is True  # 10 is within 9 + 2 tolerance


def test_missing_review_fails():
    expected = {
        "tolerance": 2,
        "expected": [
            {"plan_id": "pl001", "reviewer": "reviewer-speed", "score_range": [6, 9]},
        ]
    }
    reviews = []
    result = check_reviews_against_expected(reviews, expected)
    assert result["passed"] is False
