"""Safe benchmark runners with validation and CSV persistence."""
from __future__ import annotations
import csv
import statistics
import time
from pathlib import Path
from typing import Callable, Any
from algorithms.sorting import SORTS
from algorithms.searching import SEARCHES
from data.dataset_generator import generate_dataset, PATTERNS

ROOT = Path(__file__).resolve().parents[1]
SORT_FIELDS = ["Algorithm", "Dataset Size", "Input Pattern", "Execution Time (ms)", "Execution Time (s)", "Median Time (ms)", "Status", "Error"]
SEARCH_FIELDS = ["Algorithm", "Dataset Size", "Target Case", "Execution Time (ms)", "Execution Time (s)", "Median Time (ms)", "Status", "Correct", "Error"]

def _write(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)

def run_sorting_benchmarks(sizes=(1000, 5000, 10000, 50000, 100000, 500000, 1000000), repetitions=3,
                           quadratic_max_size=1000, seed=42, output: Path | None=None) -> list[dict[str, Any]]:
    if repetitions < 1: raise ValueError("repetitions must be at least 1")
    if any(size < 1 for size in sizes): raise ValueError("benchmark sizes must be positive")
    if quadratic_max_size < 0: raise ValueError("quadratic_max_size must be non-negative")
    rows = []
    for size in sizes:
        for pattern_index, pattern in enumerate(PATTERNS):
            base = generate_dataset(size, pattern, seed + size + pattern_index)
            expected = sorted(base)
            for name, sorter in SORTS.items():
                if name in ("Bubble Sort", "Insertion Sort") and size > quadratic_max_size:
                    rows.append({"Algorithm":name,"Dataset Size":size,"Input Pattern":pattern,"Execution Time (ms)":"","Execution Time (s)":"","Median Time (ms)":"","Status":f"Skipped (size exceeds quadratic limit {quadratic_max_size})","Error":""})
                    continue
                times=[]; error=""
                try:
                    for _ in range(repetitions):
                        work = base.copy()  # copy excluded from timer
                        start=time.perf_counter(); result=sorter(work); elapsed=time.perf_counter()-start
                        if result != expected: raise AssertionError("sorted output does not match expected order")
                        times.append(elapsed)
                    med=statistics.median(times)
                    status="OK"
                except Exception as exc:
                    med=""; status="Error"; error=f"{type(exc).__name__}: {exc}"
                rows.append({"Algorithm":name,"Dataset Size":size,"Input Pattern":pattern,"Execution Time (ms)":f"{times[-1]*1000:.6f}" if times else "","Execution Time (s)":f"{times[-1]:.9f}" if times else "","Median Time (ms)":f"{med*1000:.6f}" if times else "","Status":status,"Error":error})
    _write(output or ROOT/"results"/"sorting_results.csv", SORT_FIELDS, rows)
    return rows

def run_searching_benchmarks(sizes=(1000, 5000, 10000, 50000, 100000, 500000, 1000000), repetitions=5,
                             seed=42, output: Path | None=None) -> list[dict[str, Any]]:
    if repetitions < 1: raise ValueError("repetitions must be at least 1")
    if any(size < 1 for size in sizes): raise ValueError("benchmark sizes must be positive")
    rows=[]
    for size in sizes:
        data=generate_dataset(size, "Random", seed+size); data.sort()
        if any(data[i] > data[i + 1] for i in range(len(data) - 1)):
            raise AssertionError("search benchmark data must be sorted before Binary Search")
        cases={"Beginning":data[0] if data else None,"Middle":data[size//2] if data else None,
               "End":data[-1] if data else None,"Random":data[(seed*31)%size] if data else None,"Missing":-1}
        for case,target in cases.items():
            expected = target in data if target is not None else False
            for name, searcher in SEARCHES.items():
                times=[]; result_index=-1; error=""
                try:
                    for _ in range(repetitions):
                        start=time.perf_counter(); result_index=searcher(data,target); times.append(time.perf_counter()-start)
                    correct=(result_index >= 0) == expected and (result_index < 0 or data[result_index] == target)
                    status="OK" if correct else "Error"
                    if not correct: error="Returned index does not match expected target presence/value"
                except Exception as exc:
                    correct=False; status="Error"; error=f"{type(exc).__name__}: {exc}"
                med=statistics.median(times) if times else ""
                rows.append({"Algorithm":name,"Dataset Size":size,"Target Case":case,"Execution Time (ms)":f"{times[-1]*1000:.6f}" if times else "","Execution Time (s)":f"{times[-1]:.9f}" if times else "","Median Time (ms)":f"{med*1000:.6f}" if times else "","Status":status,"Correct":correct,"Error":error})
    _write(output or ROOT/"results"/"searching_results.csv", SEARCH_FIELDS, rows)
    return rows
