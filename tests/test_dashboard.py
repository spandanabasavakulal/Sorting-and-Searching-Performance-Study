import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from app import _persist_selected_rows
from benchmarking.benchmark import run_searching_benchmarks, run_sorting_benchmarks

ROOT = Path(__file__).resolve().parents[1]


def test_sort_benchmark_filters_and_progress_keep_skip_behavior():
    with TemporaryDirectory(prefix="dashboard-sort-test-", dir=ROOT) as temp:
        output = Path(temp) / "sorting.csv"
        progress = []
        rows = run_sorting_benchmarks(
            sizes=[5], repetitions=1, quadratic_max_size=0,
            output=output, patterns=["Random"], algorithms=["Bubble Sort", "Merge Sort"],
            progress_callback=lambda done, total, label: progress.append((done, total, label)),
        )
        assert [row["Algorithm"] for row in rows] == ["Bubble Sort", "Merge Sort"]
        assert rows[0]["Status"].startswith("Skipped")
        assert rows[1]["Status"] == "OK"
        assert progress[-1][:2] == (2, 2)
        assert len(list(csv.DictReader(output.open(encoding="utf-8", newline="")))) == 2


def test_search_benchmark_filter_runs_only_selected_algorithm():
    with TemporaryDirectory(prefix="dashboard-search-test-", dir=ROOT) as temp:
        rows = run_searching_benchmarks(
            sizes=[20], repetitions=1, output=Path(temp) / "search.csv", algorithms=["Binary Search"]
        )
        assert len(rows) == 5
        assert {row["Algorithm"] for row in rows} == {"Binary Search"}
        assert all(row["Status"] == "OK" and row["Correct"] for row in rows)


def test_dashboard_persistence_replaces_only_matching_experiments():
    with TemporaryDirectory(prefix="dashboard-merge-test-", dir=ROOT) as temp:
        output = Path(temp) / "sorting.csv"
        pd.DataFrame([
            {"Algorithm": "Merge Sort", "Dataset Size": 10, "Input Pattern": "Random", "Status": "OK"},
            {"Algorithm": "Heap Sort", "Dataset Size": 10, "Input Pattern": "Random", "Status": "OK"},
        ]).to_csv(output, index=False)
        _persist_selected_rows(output, [
            {"Algorithm": "Merge Sort", "Dataset Size": 10, "Input Pattern": "Random", "Status": "OK", "Median Time (ms)": "1.25"},
        ], ["Algorithm", "Dataset Size", "Input Pattern"])
        merged = pd.read_csv(output)
        assert len(merged) == 2
        assert merged.loc[merged.Algorithm == "Merge Sort", "Median Time (ms)"].iloc[0] == 1.25
        assert set(merged.Algorithm) == {"Merge Sort", "Heap Sort"}
