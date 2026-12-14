# Sorting and Searching Performance Analysis

## Scope and interpretation

This report derives measured comparisons only from successful CSV rows with finite, non-negative median times. Skipped and failed rows are excluded; missing measurements are never estimated or filled in. Zero-duration measurements are retained, with undefined ratios shown as n/a.

### Theoretical complexity (separate from measurements)

| Algorithm | Best case | Average case | Worst case |
|---|---:|---:|---:|
| Bubble Sort | O(n) | O(n^2) | O(n^2) |
| Insertion Sort | O(n) | O(n^2) | O(n^2) |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) |
| Quick Sort | O(n log n) | O(n log n) | O(n^2) |
| Heap Sort | O(n log n) | O(n log n) | O(n log n) |
| Linear Search | O(1) | O(n) | O(n) |
| Binary Search (sorted input) | O(1) | O(log n) | O(log n) |

The table above is theoretical algorithm analysis. The following tables are experimental observations from the CSV files and should not be interpreted as Big-O proofs.

## Sorting: measured results

### Fastest algorithm by size and input pattern

The percentage column is how much slower the runner-up was than the winner: `(runner-up / winner - 1) * 100`.

| Size | Input pattern | Fastest | Median (ms) | Runner-up | Runner-up (ms) | Difference |
|---:|---|---|---:|---|---:|---:|
| 1,000 | Random | **Quick Sort** | 3.0694 | Merge Sort | 3.09 | 0.67% slower |
| 1,000 | Reverse-sorted | **Merge Sort** | 2.7181 | Quick Sort | 2.8021 | 3.09% slower |
| 1,000 | Sorted | **Bubble Sort** | 0.0927 | Insertion Sort | 0.1668 | 79.94% slower |
| 5,000 | Random | **Quick Sort** | 18.7846 | Merge Sort | 21.3888 | 13.86% slower |
| 5,000 | Reverse-sorted | **Merge Sort** | 15.8479 | Quick Sort | 17.5985 | 11.05% slower |
| 5,000 | Sorted | **Merge Sort** | 15.6366 | Quick Sort | 17.4867 | 11.83% slower |
| 10,000 | Random | **Quick Sort** | 39.2753 | Merge Sort | 42.0739 | 7.13% slower |
| 10,000 | Reverse-sorted | **Merge Sort** | 33.9904 | Quick Sort | 37.6573 | 10.79% slower |
| 10,000 | Sorted | **Merge Sort** | 35.7852 | Quick Sort | 39.7691 | 11.13% slower |
| 50,000 | Random | **Merge Sort** | 264.374 | Quick Sort | 294.715 | 11.48% slower |
| 50,000 | Reverse-sorted | **Merge Sort** | 201.005 | Quick Sort | 215.156 | 7.04% slower |
| 50,000 | Sorted | **Merge Sort** | 193.872 | Quick Sort | 233.738 | 20.56% slower |

### Sorting speedup ratios

Pairwise speedup is `time of the first algorithm / time of the second`. A value above 1x means the second algorithm was faster; below 1x means the first was faster. These ratios compare only algorithms measured on the same size and pattern.

| Size | Pattern | First algorithm | Second algorithm | First / second (x) |
|---:|---|---|---|---:|
| 1,000 | Random | Bubble Sort | Heap Sort | 18.202x |
| 1,000 | Random | Bubble Sort | Insertion Sort | 2.178x |
| 1,000 | Random | Bubble Sort | Merge Sort | 25.487x |
| 1,000 | Random | Bubble Sort | Quick Sort | 25.658x |
| 1,000 | Random | Heap Sort | Insertion Sort | 0.120x |
| 1,000 | Random | Heap Sort | Merge Sort | 1.400x |
| 1,000 | Random | Heap Sort | Quick Sort | 1.410x |
| 1,000 | Random | Insertion Sort | Merge Sort | 11.701x |
| 1,000 | Random | Insertion Sort | Quick Sort | 11.779x |
| 1,000 | Random | Merge Sort | Quick Sort | 1.007x |
| 1,000 | Reverse-sorted | Bubble Sort | Heap Sort | 24.369x |
| 1,000 | Reverse-sorted | Bubble Sort | Insertion Sort | 1.473x |
| 1,000 | Reverse-sorted | Bubble Sort | Merge Sort | 37.302x |
| 1,000 | Reverse-sorted | Bubble Sort | Quick Sort | 36.184x |
| 1,000 | Reverse-sorted | Heap Sort | Insertion Sort | 0.060x |
| 1,000 | Reverse-sorted | Heap Sort | Merge Sort | 1.531x |
| 1,000 | Reverse-sorted | Heap Sort | Quick Sort | 1.485x |
| 1,000 | Reverse-sorted | Insertion Sort | Merge Sort | 25.329x |
| 1,000 | Reverse-sorted | Insertion Sort | Quick Sort | 24.569x |
| 1,000 | Reverse-sorted | Merge Sort | Quick Sort | 0.970x |
| 1,000 | Sorted | Bubble Sort | Heap Sort | 0.022x |
| 1,000 | Sorted | Bubble Sort | Insertion Sort | 0.556x |
| 1,000 | Sorted | Bubble Sort | Merge Sort | 0.031x |
| 1,000 | Sorted | Bubble Sort | Quick Sort | 0.033x |
| 1,000 | Sorted | Heap Sort | Insertion Sort | 24.712x |
| 1,000 | Sorted | Heap Sort | Merge Sort | 1.362x |
| 1,000 | Sorted | Heap Sort | Quick Sort | 1.485x |
| 1,000 | Sorted | Insertion Sort | Merge Sort | 0.055x |
| 1,000 | Sorted | Insertion Sort | Quick Sort | 0.060x |
| 1,000 | Sorted | Merge Sort | Quick Sort | 1.090x |
| 5,000 | Random | Heap Sort | Merge Sort | 1.255x |
| 5,000 | Random | Heap Sort | Quick Sort | 1.429x |
| 5,000 | Random | Merge Sort | Quick Sort | 1.139x |
| 5,000 | Reverse-sorted | Heap Sort | Merge Sort | 1.609x |
| 5,000 | Reverse-sorted | Heap Sort | Quick Sort | 1.449x |
| 5,000 | Reverse-sorted | Merge Sort | Quick Sort | 0.901x |
| 5,000 | Sorted | Heap Sort | Merge Sort | 1.740x |
| 5,000 | Sorted | Heap Sort | Quick Sort | 1.556x |
| 5,000 | Sorted | Merge Sort | Quick Sort | 0.894x |
| 10,000 | Random | Heap Sort | Merge Sort | 1.374x |
| 10,000 | Random | Heap Sort | Quick Sort | 1.472x |
| 10,000 | Random | Merge Sort | Quick Sort | 1.071x |
| 10,000 | Reverse-sorted | Heap Sort | Merge Sort | 1.644x |
| 10,000 | Reverse-sorted | Heap Sort | Quick Sort | 1.484x |
| 10,000 | Reverse-sorted | Merge Sort | Quick Sort | 0.903x |
| 10,000 | Sorted | Heap Sort | Merge Sort | 1.820x |
| 10,000 | Sorted | Heap Sort | Quick Sort | 1.638x |
| 10,000 | Sorted | Merge Sort | Quick Sort | 0.900x |
| 50,000 | Random | Heap Sort | Merge Sort | 1.405x |
| 50,000 | Random | Heap Sort | Quick Sort | 1.261x |
| 50,000 | Random | Merge Sort | Quick Sort | 0.897x |
| 50,000 | Reverse-sorted | Heap Sort | Merge Sort | 1.731x |
| 50,000 | Reverse-sorted | Heap Sort | Quick Sort | 1.618x |
| 50,000 | Reverse-sorted | Merge Sort | Quick Sort | 0.934x |
| 50,000 | Sorted | Heap Sort | Merge Sort | 1.952x |
| 50,000 | Sorted | Heap Sort | Quick Sort | 1.619x |
| 50,000 | Sorted | Merge Sort | Quick Sort | 0.829x |

### Execution-time growth with dataset size

Growth compares the smallest and largest measured sizes available for each algorithm and pattern. The factor is the larger-size median divided by the smaller-size median; rows are omitted when there is only one size.

| Algorithm | Pattern | From n | Median (ms) | To n | Median (ms) | Time growth |
|---|---|---:|---:|---:|---:|---:|
| Heap Sort | Random | 1,000 | 4.3267 | 50,000 | 371.57 | 85.878x |
| Heap Sort | Reverse-sorted | 1,000 | 4.1606 | 50,000 | 348.026 | 83.648x |
| Heap Sort | Sorted | 1,000 | 4.122 | 50,000 | 378.462 | 91.815x |
| Merge Sort | Random | 1,000 | 3.09 | 50,000 | 264.374 | 85.558x |
| Merge Sort | Reverse-sorted | 1,000 | 2.7181 | 50,000 | 201.005 | 73.951x |
| Merge Sort | Sorted | 1,000 | 3.0257 | 50,000 | 193.872 | 64.075x |
| Quick Sort | Random | 1,000 | 3.0694 | 50,000 | 294.715 | 96.017x |
| Quick Sort | Reverse-sorted | 1,000 | 2.8021 | 50,000 | 215.156 | 76.784x |
| Quick Sort | Sorted | 1,000 | 2.7758 | 50,000 | 233.738 | 84.206x |

### Input-order effects

For each algorithm and size, the table compares the three patterns where available. Difference is relative to the fastest measured pattern for that algorithm and size.

| Size | Algorithm | Random (ms) | Sorted (ms) | Reverse-sorted (ms) | Fastest pattern | Slowest vs fastest |
|---:|---|---:|---:|---:|---|---:|
| 1,000 | Bubble Sort | 78.7558 | 0.0927 | 101.391 | Sorted | 109275.73% |
| 1,000 | Heap Sort | 4.3267 | 4.122 | 4.1606 | Sorted | 4.97% |
| 1,000 | Insertion Sort | 36.1546 | 0.1668 | 68.8454 | Sorted | 41174.22% |
| 1,000 | Merge Sort | 3.09 | 3.0257 | 2.7181 | Reverse-sorted | 13.68% |
| 1,000 | Quick Sort | 3.0694 | 2.7758 | 2.8021 | Sorted | 10.58% |
| 5,000 | Heap Sort | 26.847 | 27.2011 | 25.5023 | Reverse-sorted | 6.66% |
| 5,000 | Merge Sort | 21.3888 | 15.6366 | 15.8479 | Sorted | 36.79% |
| 5,000 | Quick Sort | 18.7846 | 17.4867 | 17.5985 | Sorted | 7.42% |
| 10,000 | Heap Sort | 57.8009 | 65.137 | 55.8787 | Reverse-sorted | 16.57% |
| 10,000 | Merge Sort | 42.0739 | 35.7852 | 33.9904 | Reverse-sorted | 23.78% |
| 10,000 | Quick Sort | 39.2753 | 39.7691 | 37.6573 | Reverse-sorted | 5.61% |
| 50,000 | Heap Sort | 371.57 | 378.462 | 348.026 | Reverse-sorted | 8.75% |
| 50,000 | Merge Sort | 264.374 | 193.872 | 201.005 | Sorted | 36.37% |
| 50,000 | Quick Sort | 294.715 | 233.738 | 215.156 | Reverse-sorted | 36.98% |

### Evidence-based sorting conclusions

- The report used 42 valid successful sorting rows; 18 rows were excluded because they were skipped, failed, malformed, or lacked a positive measured median.
- Winners and input-order effects above are derived from recorded medians; skipped quadratic cases are not inferred or ranked.
- Big-O predicts asymptotic growth, while these measurements describe this particular Python run and hardware. Small-input rankings can reflect interpreter and timer overhead.

## Searching: measured results

Comparison uses median time for matching dataset size and target case. Binary Search is tested on ascending sorted data.

| Size | Target case | Linear (ms) | Binary (ms) | Linear / binary speedup | Binary time reduction |
|---:|---|---:|---:|---:|---:|
| 1,000 | Beginning | 0.001 | 0.0023 | 0.435x | -130.00% |
| 1,000 | End | 0.0709 | 0.0022 | 32.227x | 96.90% |
| 1,000 | Middle | 0.0345 | 0.0021 | 16.429x | 93.91% |
| 1,000 | Missing | 0.072 | 0.0018 | 40.000x | 97.50% |
| 1,000 | Random | 0.0567 | 0.0023 | 24.652x | 95.94% |
| 5,000 | Beginning | 0.0005 | 0.0025 | 0.200x | -400.00% |
| 5,000 | End | 0.3717 | 0.0028 | 132.750x | 99.25% |
| 5,000 | Middle | 0.1887 | 0.0026 | 72.577x | 98.62% |
| 5,000 | Missing | 0.4887 | 0.0031 | 157.645x | 99.37% |
| 5,000 | Random | 0.2073 | 0.0022 | 94.227x | 98.94% |
| 10,000 | Beginning | 0.0005 | 0.0029 | 0.172x | -480.00% |
| 10,000 | End | 0.7052 | 0.0048 | 146.917x | 99.32% |
| 10,000 | Middle | 0.345 | 0.0029 | 118.966x | 99.16% |
| 10,000 | Missing | 0.7186 | 0.0032 | 224.562x | 99.55% |
| 10,000 | Random | 0.2103 | 0.0024 | 87.625x | 98.86% |
| 50,000 | Beginning | 0.0005 | 0.0028 | 0.179x | -460.00% |
| 50,000 | End | 3.8182 | 0.0036 | 1060.611x | 99.91% |
| 50,000 | Middle | 2.0042 | 0.0034 | 589.471x | 99.83% |
| 50,000 | Missing | 3.8625 | 0.0032 | 1207.031x | 99.92% |
| 50,000 | Random | 1.1705 | 0.003 | 390.167x | 99.74% |

### Evidence-based searching conclusions

- The report used 40 valid successful search rows; 0 rows were excluded because they were skipped, failed, malformed, or lacked a positive measured median.
- Search speedups are reported only where both algorithms have valid measurements for the same size and target case.
- Binary Search's theoretical O(log n) applies to sorted input; Linear Search has O(n) average and worst-case time. The table is measured timing evidence, not a complexity proof.

