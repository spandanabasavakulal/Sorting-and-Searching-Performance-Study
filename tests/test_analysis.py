import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from analysis.performance_analysis import generate_analysis


def _write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def test_analysis_uses_only_successful_measured_rows():
    with TemporaryDirectory(prefix="analysis-test-", dir=Path(__file__).resolve().parents[1]) as temp_dir:
        tmp_path = Path(temp_dir)
        _write_csv(tmp_path / "sorting_results.csv",
               ["Algorithm", "Dataset Size", "Input Pattern", "Median Time (ms)", "Status"], [
                   {"Algorithm": "Merge Sort", "Dataset Size": 100, "Input Pattern": "Random", "Median Time (ms)": 2, "Status": "OK"},
                   {"Algorithm": "Quick Sort", "Dataset Size": 100, "Input Pattern": "Random", "Median Time (ms)": 1, "Status": "OK"},
                   {"Algorithm": "Bubble Sort", "Dataset Size": 100, "Input Pattern": "Random", "Median Time (ms)": 0.01, "Status": "Skipped"},
                   {"Algorithm": "Heap Sort", "Dataset Size": 100, "Input Pattern": "Random", "Median Time (ms)": 0.02, "Status": "Error"},
               ])
        _write_csv(tmp_path / "searching_results.csv",
               ["Algorithm", "Dataset Size", "Target Case", "Median Time (ms)", "Status"], [
                   {"Algorithm": "Linear Search", "Dataset Size": 100, "Target Case": "Missing", "Median Time (ms)": 1, "Status": "OK"},
                   {"Algorithm": "Binary Search", "Dataset Size": 100, "Target Case": "Missing", "Median Time (ms)": 0.1, "Status": "OK"},
                   {"Algorithm": "Linear Search", "Dataset Size": 100, "Target Case": "Beginning", "Median Time (ms)": 0, "Status": "OK"},
                   {"Algorithm": "Binary Search", "Dataset Size": 100, "Target Case": "Beginning", "Median Time (ms)": 0, "Status": "OK"},
               ])

        report = generate_analysis(tmp_path)

        assert "**Quick Sort**" in report
        assert "Merge Sort | Quick Sort | 2.000x" in report
        assert "| 100 | Missing | 1 | 0.1 | 10.000x | 90.00% |" in report
        assert "0.01" not in report and "0.02" not in report
        assert "2 valid successful sorting rows" in report
        assert "4 valid successful search rows" in report
        assert "n/a (zero denominator)" in report
        assert (tmp_path / "performance_analysis.md").read_text(encoding="utf-8") == report
