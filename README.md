# Sorting and Searching Performance Study

A reproducible Python CLI study comparing five hand-written sorting algorithms and two searching algorithms. It records measured times, validates outputs, writes CSV files, and generates plots and a data-driven Markdown report. The checked-in CSV and Markdown files are outputs from benchmark runs; rerun the application to replace them with measurements from your machine.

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
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Choose a menu operation. Benchmark options prompt for dataset sizes, repetitions, and the maximum size for Bubble/Insertion Sort. Defaults are 1,000 through 1,000,000 elements, three repetitions, and a conservative 1,000-element quadratic-algorithm cap. Rows above that cap are explicitly marked skipped. For a quick workflow check, enter `100` for size, `1` for repetitions, and `100` for the quadratic cap. Options 5 and 6 generate plots and analysis from available CSVs.

Run tests with `python -m pytest -q`.

## Streamlit analytics dashboard

Install the dashboard dependencies with the same requirements file:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The dashboard is a separate interface; `python main.py` continues to launch the existing CLI. The sidebar contains Overview, Sorting Comparison, Searching Comparison, Benchmark Runner, Performance Visualizations, Complexity Analysis, and Results Explorer pages. Overview KPIs and interactive Plotly charts use the current CSV measurements. Successful rows are used for timing charts, while failed or skipped rows remain inspectable in result tables. CSV download buttons export the available result files.

The Benchmark Runner lets you choose dataset size, repetitions, sorting input pattern, algorithms, and the quadratic-sort safety limit. It calls the existing benchmark functions, including their correctness checks and explicit skip records, and shows experiment progress. New runs replace matching experiment keys in the corresponding CSV while preserving unrelated historical rows. Sorting runs update `results/sorting_results.csv`; searching runs update `results/searching_results.csv`. No values are generated for display in place of measurements.

Complexity Analysis presents theoretical Big-O separately from the measured analysis report. Missing CSVs and reports are handled with guidance in the dashboard. CSV reads are cached against file modification times and refreshed after dashboard benchmarks.

## Benchmark methodology and datasets

NumPy's `default_rng` creates integer datasets using a fixed seed. The same generated dataset is supplied to each applicable sorter for a size/pattern experiment. Each repetition sorts an independent copy, with copy time excluded from the timer. `time.perf_counter()` measures algorithm duration; CSV stores the final repetition in milliseconds and seconds plus the median across repetitions. Correctness is checked against an independently prepared expected result. Errors are recorded per algorithm rather than aborting the run.

Search experiments use sorted random data and cover beginning, middle, end, a seeded random position, and a missing target. They record correctness and measured times for both algorithms. Duplicate values may occur, so correctness checks that the returned index points to the target, not that it is one particular duplicate.

Generated files:

- `results/sorting_results.csv`
- `results/searching_results.csv`
- `results/performance_analysis.md`
- `visualization/graphs/sorting_comparison.png`
- `visualization/graphs/searching_comparison.png`
- `visualization/graphs/input_pattern_comparison_n_<size>.png` (one per measured dataset size)
- `visualization/graphs/theoretical_complexity.png`

Plots based on algorithms use successful measured rows from the result CSVs and omit skipped/error rows. Input-pattern comparisons are written as separate `input_pattern_comparison_n_<size>.png` charts. Each chart compares Random, Sorted, and Reverse-sorted medians at exactly the dataset size stated in its title; missing or skipped algorithm/pattern combinations have no bar and are never shown as zero. The chart uses a logarithmic time axis when all included measurements are positive, so fast algorithms remain visible beside slower ones. The theoretical complexity graph is deliberately modelled from Big-O growth functions and is not a benchmark graph. The report describes measured trends by size and input order. Binary Search should scale more gently than Linear Search on large sorted datasets; runtime measurements can vary with machine load and Python version.

## Automated performance analysis

Choose menu option 6 to generate `results/performance_analysis.md` from the current CSV files. The report keeps theoretical best/average/worst-case complexity in its own section, separate from measured timing conclusions. It filters to successful rows with valid, finite, non-negative median times and ignores skipped, failed, malformed, or missing measurements. Genuine zero-duration readings are retained; ratios with zero denominators are shown as unavailable.

The report includes:

- The fastest sorting algorithm for every measured dataset size and input pattern, plus the runner-up's percentage difference.
- Pairwise sorting speedup ratios for algorithms measured on the same size and pattern. Ratios are defined as first algorithm time divided by second algorithm time, so values above 1x mean the second was faster.
- Time growth from the smallest to largest measured size for each available algorithm/pattern series.
- Random, sorted, and reverse-sorted timing comparisons by algorithm and size.
- Linear-versus-Binary Search median comparisons, speedup ratios, and Binary Search time reduction for matching target cases and sizes.
- Evidence counts and conclusions that do not infer skipped results or invent missing timings. Undefined comparisons caused by a zero-duration reading are marked `n/a`.

All measured comparisons use the `Median Time (ms)` values in the CSVs. The report contains no benchmark results until a benchmark has produced those CSV rows. Complexity claims are theoretical and are labeled separately from machine-specific measurements.

## Reading the results

Small inputs can be dominated by interpreter and timing overhead. Bubble Sort and Insertion Sort have quadratic average/worst-case growth, so large runs are skipped by default instead of consuming excessive time. Merge Sort and Heap Sort have O(n log n) worst-case guarantees. Randomized Quick Sort is often fast in practice, but its worst case remains O(n²). Binary Search offers logarithmic lookup on sorted data; account separately for the cost of sorting if data is not already sorted.

The analysis is generated from available measurements and does not claim results before a benchmark is run. Hardware, background load, Python version, and repetition count affect results. The configured quadratic cutoff is a safety control rather than an assertion that every smaller case will be fast.

## Future enhancements

Potential extensions include confidence intervals, memory usage measurements, alternate pivot policies, partially sorted and duplicate-heavy datasets, and noninteractive command-line arguments.
