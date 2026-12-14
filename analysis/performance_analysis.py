"""Create an evidence-based Markdown analysis from benchmark CSV files.

Only rows with Status == ``OK`` and a finite, positive measured median are
used for timing comparisons. Theoretical complexity is presented separately.
"""
from __future__ import annotations

from pathlib import Path
import math
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SORT_COMPLEXITY = {
    "Bubble Sort": ("O(n)", "O(n^2)", "O(n^2)"),
    "Insertion Sort": ("O(n)", "O(n^2)", "O(n^2)"),
    "Merge Sort": ("O(n log n)", "O(n log n)", "O(n log n)"),
    "Quick Sort": ("O(n log n)", "O(n log n)", "O(n^2)"),
    "Heap Sort": ("O(n log n)", "O(n log n)", "O(n log n)"),
}


def _read_successful(path: Path, required: tuple[str, ...]) -> tuple[pd.DataFrame, int]:
    if not path.exists():
        return pd.DataFrame(columns=list(required)), 0
    frame = pd.read_csv(path)
    if not set(required).issubset(frame.columns):
        return pd.DataFrame(columns=list(required)), len(frame)
    total = len(frame)
    frame = frame[frame["Status"].astype(str).str.strip().str.casefold() == "ok"].copy()
    for column in ("Dataset Size", "Median Time (ms)"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame.dropna(subset=["Dataset Size", "Median Time (ms)"])
    frame = frame[(frame["Dataset Size"] > 0) & (frame["Median Time (ms)"] >= 0)]
    frame = frame[frame["Median Time (ms)"].map(math.isfinite)]
    return frame, total - len(frame)


def _ms(value: float) -> str:
    return f"{value:.6g}"


def _sorting_report(frame: pd.DataFrame, excluded: int, lines: list[str]) -> None:
    lines.extend(["## Sorting: measured results", ""])
    if frame.empty:
        lines.extend(["No valid successful sorting measurements are available.", ""])
        return
    grouped = frame.groupby(["Dataset Size", "Input Pattern", "Algorithm"])["Median Time (ms)"].median()

    lines.extend([
        "### Fastest algorithm by size and input pattern", "",
        "The percentage column is how much slower the runner-up was than the winner: `(runner-up / winner - 1) * 100`.", "",
        "| Size | Input pattern | Fastest | Median (ms) | Runner-up | Runner-up (ms) | Difference |",
        "|---:|---|---|---:|---|---:|---:|",
    ])
    for (size, pattern), values in grouped.groupby(level=[0, 1]):
        ranked = values.droplevel([0, 1]).sort_values()
        winner, best_time = ranked.index[0], float(ranked.iloc[0])
        if len(ranked) > 1:
            second, second_time = ranked.index[1], float(ranked.iloc[1])
            diff_text = f"{(second_time / best_time - 1) * 100:.2f}% slower" if best_time else "n/a (zero baseline)"
            second_text, second_ms = second, _ms(second_time)
        else:
            second_text, second_ms, diff_text = "—", "—", "—"
        lines.append(f"| {int(size):,} | {pattern} | **{winner}** | {_ms(best_time)} | {second_text} | {second_ms} | {diff_text} |")

    lines.extend([
        "", "### Sorting speedup ratios", "",
        "Pairwise speedup is `time of the first algorithm / time of the second`. A value above 1x means the second algorithm was faster; below 1x means the first was faster. These ratios compare only algorithms measured on the same size and pattern.", "",
        "| Size | Pattern | First algorithm | Second algorithm | First / second (x) |",
        "|---:|---|---|---|---:|",
    ])
    for (size, pattern), values in grouped.groupby(level=[0, 1]):
        vals = values.droplevel([0, 1])
        names = sorted(vals.index)
        for i, first in enumerate(names):
            for second in names[i + 1:]:
                denominator = float(vals[second])
                ratio_text = f"{float(vals[first]) / denominator:.3f}x" if denominator else "n/a (zero denominator)"
                lines.append(f"| {int(size):,} | {pattern} | {first} | {second} | {ratio_text} |")

    lines.extend([
        "", "### Execution-time growth with dataset size", "",
        "Growth compares the smallest and largest measured sizes available for each algorithm and pattern. The factor is the larger-size median divided by the smaller-size median; rows are omitted when there is only one size.", "",
        "| Algorithm | Pattern | From n | Median (ms) | To n | Median (ms) | Time growth |",
        "|---|---|---:|---:|---:|---:|---:|",
    ])
    for (algorithm, pattern), values in frame.groupby(["Algorithm", "Input Pattern"]):
        by_size = values.groupby("Dataset Size")["Median Time (ms)"].median().sort_index()
        if len(by_size) < 2:
            continue
        lo, hi = by_size.index[0], by_size.index[-1]
        initial = float(by_size.loc[lo]); final = float(by_size.loc[hi])
        growth = f"{final / initial:.3f}x" if initial else "n/a (zero baseline)"
        lines.append(f"| {algorithm} | {pattern} | {int(lo):,} | {_ms(initial)} | {int(hi):,} | {_ms(final)} | {growth} |")

    lines.extend(["", "### Input-order effects", "", "For each algorithm and size, the table compares the three patterns where available. Difference is relative to the fastest measured pattern for that algorithm and size.", "",
                  "| Size | Algorithm | Random (ms) | Sorted (ms) | Reverse-sorted (ms) | Fastest pattern | Slowest vs fastest |",
                  "|---:|---|---:|---:|---:|---|---:|"])
    patterns = {"Random": "Random", "Sorted": "Sorted", "Reverse-sorted": "Reverse-sorted"}
    order = frame.groupby(["Dataset Size", "Algorithm", "Input Pattern"])["Median Time (ms)"].median()
    for (size, algorithm), vals in order.groupby(level=[0, 1]):
        pvals = vals.droplevel([0, 1])
        present = pvals.dropna()
        if present.empty:
            continue
        fastest = present.idxmin(); slowest = present.max(); fastest_time = float(present.min())
        slowdown = (float(slowest) / fastest_time - 1) * 100 if fastest_time else None
        cells = [_ms(float(pvals[p])) if p in pvals.index else "—" for p in patterns.values()]
        slowdown_text = f"{slowdown:.2f}%" if slowdown is not None else "n/a (zero baseline)"
        lines.append(f"| {int(size):,} | {algorithm} | {cells[0]} | {cells[1]} | {cells[2]} | {fastest} | {slowdown_text} |")

    lines.extend(["", "### Evidence-based sorting conclusions", "",
                  f"- The report used {len(frame)} valid successful sorting rows; {excluded} rows were excluded because they were skipped, failed, malformed, or lacked a positive measured median.",
                  "- Winners and input-order effects above are derived from recorded medians; skipped quadratic cases are not inferred or ranked.",
                  "- Big-O predicts asymptotic growth, while these measurements describe this particular Python run and hardware. Small-input rankings can reflect interpreter and timer overhead.", ""])


def _search_report(frame: pd.DataFrame, excluded: int, lines: list[str]) -> None:
    lines.extend(["## Searching: measured results", ""])
    if frame.empty:
        lines.extend(["No valid successful searching measurements are available.", ""])
        return
    grouped = frame.groupby(["Dataset Size", "Target Case", "Algorithm"])["Median Time (ms)"].median().unstack("Algorithm")
    linear_name, binary_name = "Linear Search", "Binary Search"
    lines.extend(["Comparison uses median time for matching dataset size and target case. Binary Search is tested on ascending sorted data.", "",
                  "| Size | Target case | Linear (ms) | Binary (ms) | Linear / binary speedup | Binary time reduction |",
                  "|---:|---|---:|---:|---:|---:|"])
    for (size, target), row in grouped.iterrows():
        if linear_name not in row or binary_name not in row or pd.isna(row[linear_name]) or pd.isna(row[binary_name]):
            continue
        linear, binary = float(row[linear_name]), float(row[binary_name])
        reduction = f"{(linear - binary) / linear * 100:.2f}%" if linear else "n/a (zero baseline)"
        ratio = f"{linear / binary:.3f}x" if binary else "n/a (zero denominator)"
        lines.append(f"| {int(size):,} | {target} | {_ms(linear)} | {_ms(binary)} | {ratio} | {reduction} |")
    lines.extend(["", "### Evidence-based searching conclusions", "",
                  f"- The report used {len(frame)} valid successful search rows; {excluded} rows were excluded because they were skipped, failed, malformed, or lacked a positive measured median.",
                  "- Search speedups are reported only where both algorithms have valid measurements for the same size and target case.",
                  "- Binary Search's theoretical O(log n) applies to sorted input; Linear Search has O(n) average and worst-case time. The table is measured timing evidence, not a complexity proof.", ""])


def generate_analysis(results_dir: Path | None = None, output: Path | None = None) -> str:
    """Write and return a detailed report using only valid successful CSV rows."""
    src = results_dir or ROOT / "results"
    sort, sort_excluded = _read_successful(src / "sorting_results.csv", ("Status", "Dataset Size", "Input Pattern", "Algorithm", "Median Time (ms)"))
    search, search_excluded = _read_successful(src / "searching_results.csv", ("Status", "Dataset Size", "Target Case", "Algorithm", "Median Time (ms)"))
    lines = [
        "# Sorting and Searching Performance Analysis", "",
        "## Scope and interpretation", "",
        "This report derives measured comparisons only from successful CSV rows with finite, non-negative median times. Skipped and failed rows are excluded; missing measurements are never estimated or filled in. Zero-duration measurements are retained, with undefined ratios shown as n/a.", "",
        "### Theoretical complexity (separate from measurements)", "",
        "| Algorithm | Best case | Average case | Worst case |",
        "|---|---:|---:|---:|",
    ]
    for name, values in SORT_COMPLEXITY.items():
        lines.append(f"| {name} | {values[0]} | {values[1]} | {values[2]} |")
    lines.extend(["| Linear Search | O(1) | O(n) | O(n) |", "| Binary Search (sorted input) | O(1) | O(log n) | O(log n) |", "",
                  "The table above is theoretical algorithm analysis. The following tables are experimental observations from the CSV files and should not be interpreted as Big-O proofs.", ""])
    _sorting_report(sort, sort_excluded, lines)
    _search_report(search, search_excluded, lines)
    report = "\n".join(lines).replace("\n\n\n", "\n\n")
    target = output or src / "performance_analysis.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(report + "\n", encoding="utf-8")
    return report + "\n"
