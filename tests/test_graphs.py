import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from visualization.graphs import generate_graphs


def test_input_pattern_graphs_are_split_by_size_and_omit_skips():
    with TemporaryDirectory(prefix="graph-test-", dir=Path(__file__).resolve().parents[1]) as temp:
        root = Path(temp)
        results = root / "results"
        results.mkdir()
        fields = ["Algorithm", "Dataset Size", "Input Pattern", "Median Time (ms)", "Status"]
        rows = []
        for pattern, time_ms in [("Random", 3), ("Sorted", 2), ("Reverse-sorted", 4)]:
            rows.append({"Algorithm": "Merge Sort", "Dataset Size": 10, "Input Pattern": pattern,
                         "Median Time (ms)": time_ms, "Status": "OK"})
        rows.extend([
            {"Algorithm": "Merge Sort", "Dataset Size": 20, "Input Pattern": "Random", "Median Time (ms)": 6, "Status": "OK"},
            {"Algorithm": "Merge Sort", "Dataset Size": 20, "Input Pattern": "Sorted", "Median Time (ms)": 5, "Status": "OK"},
            {"Algorithm": "Merge Sort", "Dataset Size": 20, "Input Pattern": "Reverse-sorted", "Median Time (ms)": "", "Status": "Skipped"},
            {"Algorithm": "Heap Sort", "Dataset Size": 30, "Input Pattern": "Random", "Median Time (ms)": 9, "Status": "Error"},
        ])
        with (results / "sorting_results.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

        generated = generate_graphs(results_dir=results, output_dir=root / "graphs")
        pattern_graphs = sorted(path.name for path in generated if path.name.startswith("input_pattern_comparison"))

        assert pattern_graphs == ["input_pattern_comparison_n_10.png", "input_pattern_comparison_n_20.png"]
        assert all((root / "graphs" / name).is_file() for name in pattern_graphs)
