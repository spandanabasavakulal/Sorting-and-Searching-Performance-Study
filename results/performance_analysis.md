# Sorting and Searching Performance Analysis

This report uses only successful measurements present in the result CSV files. Empty datasets are explicitly reported as unavailable.

## Sorting findings

Fastest measured sorter by size and pattern:
- 1,000 elements, Random: **Quick Sort** (3.0694 ms median).
- 1,000 elements, Reverse-sorted: **Merge Sort** (2.7181 ms median).
- 1,000 elements, Sorted: **Bubble Sort** (0.0927 ms median).
- 5,000 elements, Random: **Quick Sort** (18.7846 ms median).
- 5,000 elements, Reverse-sorted: **Merge Sort** (15.8479 ms median).
- 5,000 elements, Sorted: **Merge Sort** (15.6366 ms median).
- 10,000 elements, Random: **Quick Sort** (39.2753 ms median).
- 10,000 elements, Reverse-sorted: **Merge Sort** (33.9904 ms median).
- 10,000 elements, Sorted: **Merge Sort** (35.7852 ms median).
- 50,000 elements, Random: **Merge Sort** (264.3742 ms median).
- 50,000 elements, Reverse-sorted: **Merge Sort** (201.0049 ms median).
- 50,000 elements, Sorted: **Merge Sort** (193.8719 ms median).

Larger datasets generally take longer; the exact measured trend by algorithm is:
- Heap Sort: 1,000 elements → 4.1606 ms; 50,000 elements → 371.5701 ms.
- Merge Sort: 1,000 elements → 3.0257 ms; 50,000 elements → 201.0049 ms.
- Quick Sort: 1,000 elements → 2.8021 ms; 50,000 elements → 233.7383 ms.

Quadratic algorithms are restricted by the configured size limit; skipped rows are not treated as measurements. Their expected O(n²) growth explains the limit. Merge Sort and Heap Sort have O(n log n) worst-case time, while randomized Quick Sort is typically O(n log n) but retains an O(n²) worst case.

Input-order effects from measured medians:
- Bubble Sort: fastest pattern was Sorted and slowest was Reverse-sorted.
- Heap Sort: fastest pattern was Reverse-sorted and slowest was Sorted.
- Insertion Sort: fastest pattern was Sorted and slowest was Reverse-sorted.
- Merge Sort: fastest pattern was Reverse-sorted and slowest was Random.
- Quick Sort: fastest pattern was Reverse-sorted and slowest was Random.

## Searching findings

- At 1,000 elements, measured median by algorithm: Binary Search 0.0022 ms, Linear Search 0.0567 ms.
- At 5,000 elements, measured median by algorithm: Binary Search 0.0026 ms, Linear Search 0.2073 ms.
- At 10,000 elements, measured median by algorithm: Binary Search 0.0029 ms, Linear Search 0.3450 ms.
- At 50,000 elements, measured median by algorithm: Binary Search 0.0032 ms, Linear Search 2.0042 ms.
Binary Search has O(log n) time on sorted input; Linear Search has O(n) average and worst-case time. The actual comparisons above are the experimental evidence for this run.
