import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from merge_plan_partials import merge_partials


def test_merge_two_partials(tmp_path):
    run_dir = tmp_path / "2026-04-12-1030"
    run_dir.mkdir()

    (run_dir / "plans.json.part-p001").write_text(json.dumps({
        "run_id": "2026-04-12-1030",
        "plans": [
            {"id": "p001-1", "persona_id": "p001", "title": "Plan A"},
            {"id": "p001-2", "persona_id": "p001", "title": "Plan B"},
        ]
    }, ensure_ascii=False))

    (run_dir / "plans.json.part-p002").write_text(json.dumps({
        "run_id": "2026-04-12-1030",
        "plans": [
            {"id": "p002-1", "persona_id": "p002", "title": "Plan C"},
        ]
    }, ensure_ascii=False))

    merge_partials(str(run_dir))

    merged = json.loads((run_dir / "plans.json").read_text())
    assert merged["count"] == 3
    assert [p["id"] for p in merged["plans"]] == ["pl001", "pl002", "pl003"]
    assert merged["plans"][0]["title"] == "Plan A"
    assert merged["plans"][2]["persona_id"] == "p002"


def test_merge_preserves_ordering_by_persona_id(tmp_path):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    for pid in ["p002", "p001", "p003"]:
        (run_dir / f"plans.json.part-{pid}").write_text(json.dumps({
            "run_id": "run",
            "plans": [{"id": f"{pid}-1", "persona_id": pid, "title": f"T-{pid}"}]
        }, ensure_ascii=False))

    merge_partials(str(run_dir))
    merged = json.loads((run_dir / "plans.json").read_text())
    assert [p["persona_id"] for p in merged["plans"]] == ["p001", "p002", "p003"]
    assert [p["id"] for p in merged["plans"]] == ["pl001", "pl002", "pl003"]


def test_merge_empty_when_no_partials(tmp_path):
    run_dir = tmp_path / "empty"
    run_dir.mkdir()
    merge_partials(str(run_dir))
    merged = json.loads((run_dir / "plans.json").read_text())
    assert merged["count"] == 0
    assert merged["plans"] == []
