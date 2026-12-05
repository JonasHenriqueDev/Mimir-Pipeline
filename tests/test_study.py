import csv

from mimir_pipeline.demo import create_demo
from mimir_pipeline.orchestration import execute
from mimir_pipeline.reporting import load_run_results
from mimir_pipeline.study import consolidate, run_row, sample_inspection


def test_run_row_separates_fix_attempts_and_duration(tmp_path):
    directory = execute(create_demo(tmp_path), progress=lambda _: None)
    for run in load_run_results(directory):
        row = run_row(run, "python")
        assert row["fix_attempts"] == row["attempts"] - row["filtered"]
        assert row["relative_reduction_pct"] is not None


def test_consolidate_ignores_simulated_runs(tmp_path):
    directory = execute(create_demo(tmp_path), progress=lambda _: None)
    summary = consolidate([directory], tmp_path / "out")
    assert summary["runs"] == 0
    assert (tmp_path / "out" / "pairs.csv").is_file()


def test_inspection_sheet_has_blank_judgement_fields(tmp_path):
    directory = execute(create_demo(tmp_path), progress=lambda _: None)
    count = sample_inspection([directory], tmp_path / "ins.csv", per_project=2, seed=1)
    assert count >= 1
    with (tmp_path / "ins.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    assert all(row["attends_issue"] == "" for row in rows)
    assert {row["condition"] for row in rows} <= {"A", "B"}
