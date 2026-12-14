# Sorting and Searching Performance Study

A reproducible Python CLI study comparing five hand-written sorting algorithms and two searching algorithms. It records measured times, validates outputs, writes CSV files, and generates plots and a data-driven Markdown report. No performance results are bundled: generate them by running the application.

## Problem and objectives

Algorithmic complexity predicts growth as input size increases, but practical time also depends on implementation, data order, interpreter, and hardware. This project measures those effects on random, sorted, and reverse-sorted integer datasets and presents observations alongside theoretical complexity.

## Technologies

Python 3.10+, NumPy (reproducible data), Pandas (plot/report aggregation), Matplotlib (plots), and pytest (algorithm validation).

## Algorithms and complexity

| Algorithm | Best | Average | Worst | Auxiliary space |
|---|---:|---:|---:|---:|
| Bubble Sort (early exit) | O(n) | O(n²) | O(n²) | O(1) |
| Insertion Sort | O(n) | O(n²) | O(n²) | O(1) |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) |
| Randomized three-way Quick Sort | O(n log n) | O(n log n) | O(n²) | O(n) worst-case explicit stack |
| Heap Sort | O(n log n) | O(n log n) | O(n log n) | O(1) |
| Linear Search | O(1) | O(n) | O(n) | O(1) |
| Binary Search | O(1) | O(log n) | O(log n) | O(1) |

Sorting routines are implemented manually and mutate/return the supplied list. Dataset setup may use Python ordering operations; those operations are not the algorithms being benchmarked. Binary Search requires ascending input.

## Architecture

```text
algorithms/       sorting and searching implementations
data/             seeded NumPy dataset generation
benchmarking/     timing, validation, skips, CSV output
visualization/    graph generation; graphs/ stores PNGs
analysis/          report generated from actual CSV rows
results/           generated CSV and Markdown output
tests/              pytest algorithm tests
main.py             interactive menu
```

## Install and run

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py main.py
```

Choose a menu operation. Benchmark options prompt for dataset sizes, repetitions, and the maximum size for Bubble/Insertion Sort. Defaults are 1,000 through 1,000,000 elements, three repetitions, and a conservative 1,000-element quadratic-algorithm cap. Rows above that cap are explicitly marked skipped. For a quick workflow check, enter `100` for size, `1` for repetitions, and `100` for the quadratic cap. Options 5 and 6 generate plots and analysis from available CSVs.

Run tests with `py -m pytest -q`.

## Benchmark methodology and datasets

NumPy's `default_rng` creates integer datasets using a fixed seed. The same generated dataset is supplied to each applicable sorter for a size/pattern experiment. Each repetition sorts an independent copy, with copy time excluded from the timer. `time.perf_counter()` measures algorithm duration; CSV stores the final repetition in milliseconds and seconds plus the median across repetitions. Correctness is checked against an independently prepared expected result. Errors are recorded per algorithm rather than aborting the run.

Search experiments use sorted random data and cover beginning, middle, end, a seeded random position, and a missing target. They record correctness and measured times for both algorithms. Duplicate values may occur, so correctness checks that the returned index points to the target, not that it is one particular duplicate.

Generated files:

- `results/sorting_results.csv`
- `results/searching_results.csv`
- `results/performance_analysis.md`
- `visualization/graphs/sorting_comparison.png`
- `visualization/graphs/searching_comparison.png`
- `visualization/graphs/input_pattern_comparison.png`
- `visualization/graphs/theoretical_complexity.png`

Plots based on algorithms use measured rows from the result CSVs and omit skipped/error rows. The theoretical complexity graph is deliberately modelled from Big-O growth functions and is not a benchmark graph. The report describes fastest algorithms and measured trends by size and input order. Binary Search should scale more gently than Linear Search on large sorted datasets; runtime measurements can vary with machine load and Python version.

## Reading the results

Small inputs can be dominated by interpreter and timing overhead. Bubble Sort and Insertion Sort have quadratic average/worst-case growth, so large runs are skipped by default instead of consuming excessive time. Merge Sort and Heap Sort have O(n log n) worst-case guarantees. Randomized Quick Sort is often fast in practice, but its worst case remains O(n²). Binary Search offers logarithmic lookup on sorted data; account separately for the cost of sorting if data is not already sorted.

The analysis is generated from available measurements and does not claim results before a benchmark is run. Hardware, background load, Python version, and repetition count affect results. The configured quadratic cutoff is a safety control rather than an assertion that every smaller case will be fast.

## Future enhancements

Potential extensions include confidence intervals, memory usage measurements, alternate pivot policies, partially sorted and duplicate-heavy datasets, and noninteractive command-line arguments.
