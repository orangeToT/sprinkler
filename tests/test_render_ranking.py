import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from render_ranking import render_ranking


SAMPLE_AGGREGATE = {
    "run_id": "2026-04-12-1030",
    "total_plans": 2,
    "passed_plans": 1,
    "ranking": [
        {
            "plan_id": "pl017",
            "total": 8.42,
            "passed_all_gates": True,
            "hard_gates": {"time_fit": True, "legal_basic": True, "retreat_safety": True, "day_job_compat": True},
            "axes": {
                "speed": {"mean": 9.2, "stddev": 0.4, "n": 4, "variance_flag": False},
                "fit": {"mean": 8.8, "stddev": 0.5, "n": 4, "variance_flag": False},
                "unit_economics": {"mean": 8.0, "stddev": 0.7, "n": 4, "variance_flag": False},
                "market": {"mean": 7.5, "stddev": 1.8, "n": 4, "variance_flag": False},
                "novelty": {"mean": 6.0, "stddev": 2.3, "n": 4, "variance_flag": True},
                "moat": {"mean": 7.0, "stddev": 1.0, "n": 4, "variance_flag": False},
            },
            "plan": {
                "id": "pl017",
                "persona_id": "p006",
                "title": "開業医向け予約リマインダ自動化 Slack/LINE Bot",
                "summary": "開業医向けに予約リマインダを Slack/LINE 経由で自動送信する SaaS。",
                "target_customer": "開業医",
                "value_proposition": "ドタキャン削減",
                "monetization": "月額3000円サブスク",
                "initial_cost_jpy": 30000,
                "operating_hours_weekly": 6,
                "first_revenue_weeks": 3,
                "key_risks": ["医療系コンプラ"],
                "moat_source": ["予約履歴データ"],
            },
        }
    ],
    "all_plans": [],
}


def test_renders_top1_header():
    md = render_ranking(SAMPLE_AGGREGATE, top_k=10)
    assert "# Ranking" in md
    assert "2026-04-12-1030" in md
    assert "Passed hard gates**: 1" in md or "Passed hard gates: 1" in md


def test_renders_plan_title_and_score():
    md = render_ranking(SAMPLE_AGGREGATE, top_k=10)
    assert "#1" in md
    assert "pl017" in md
    assert "8.42" in md
    assert "開業医向け予約リマインダ" in md


def test_variance_flag_marker():
    md = render_ranking(SAMPLE_AGGREGATE, top_k=10)
    assert "⚠" in md  # variance flag present for novelty


def test_top_k_caps_ranking_length():
    agg = dict(SAMPLE_AGGREGATE)
    agg["ranking"] = SAMPLE_AGGREGATE["ranking"] * 15
    md = render_ranking(agg, top_k=5)
    assert md.count("#1") == 1
    assert "#5" in md
    assert "#6" not in md


def test_empty_ranking_shows_placeholder():
    agg = {
        "run_id": "x",
        "total_plans": 3,
        "passed_plans": 0,
        "ranking": [],
        "all_plans": [],
    }
    md = render_ranking(agg, top_k=10)
    assert "passed hard gates" in md.lower() or "no plans" in md.lower() or "Passed" in md
