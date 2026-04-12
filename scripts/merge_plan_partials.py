#!/usr/bin/env python3
"""Merge per-persona plan partials into a single plans.json with sequential IDs."""

import glob
import json
import os
import sys


def merge_partials(run_dir: str) -> None:
    partial_paths = sorted(glob.glob(os.path.join(run_dir, "plans.json.part-*")))
    collected = []
    run_id = os.path.basename(run_dir.rstrip("/")) or "unknown"

    for path in partial_paths:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        run_id = data.get("run_id", run_id)
        collected.extend(data.get("plans", []))

    collected.sort(key=lambda p: (p.get("persona_id", ""), p.get("id", "")))

    for idx, plan in enumerate(collected, start=1):
        plan["id"] = f"pl{idx:03d}"

    merged = {
        "run_id": run_id,
        "count": len(collected),
        "plans": collected,
    }

    out_path = os.path.join(run_dir, "plans.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)


def main(argv: list) -> int:
    if len(argv) != 2:
        print("usage: merge_plan_partials.py <run-dir>", file=sys.stderr)
        return 1
    merge_partials(argv[1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
