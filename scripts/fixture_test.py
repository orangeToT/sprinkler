#!/usr/bin/env python3
"""Regression checker for sprinkler fixture runs."""

import json
import sys
from typing import Dict, List


def check_reviews_against_expected(
    reviews: List[Dict], expected: Dict
) -> Dict:
    tolerance = expected.get("tolerance", 2)
    failures = []

    by_key = {}
    for r in reviews:
        key = (r["plan_id"], r["reviewer"])
        if key not in by_key:
            by_key[key] = []
        by_key[key].append(r.get("score"))

    for e in expected["expected"]:
        key = (e["plan_id"], e["reviewer"])
        lo, hi = e["score_range"]
        lo -= tolerance
        hi += tolerance

        scores = by_key.get(key, [])
        if not scores:
            failures.append({"key": key, "error": "no review produced"})
            continue
        score = next((s for s in scores if s is not None), None)
        if score is None or not (lo <= score <= hi):
            failures.append({
                "key": key,
                "score": score,
                "allowed": [lo, hi],
                "error": "out of tolerance",
            })

    return {"passed": len(failures) == 0, "failures": failures}


def main(argv: List[str]) -> int:
    if len(argv) < 3:
        print("usage: fixture_test.py <reviews-jsonl-dir> <reviews-expected.json>", file=sys.stderr)
        return 1
    import glob
    reviews = []
    for f in sorted(glob.glob(f"{argv[1]}/*.jsonl")):
        for line in open(f):
            line = line.strip()
            if line:
                reviews.append(json.loads(line))
    expected = json.load(open(argv[2]))
    result = check_reviews_against_expected(reviews, expected)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
