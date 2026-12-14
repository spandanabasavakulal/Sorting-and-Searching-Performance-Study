"""In-place comparison sorting algorithms returning the sorted input list."""
from __future__ import annotations
import random
from typing import TypeVar

T = TypeVar("T")

def bubble_sort(values: list[T]) -> list[T]:
    n = len(values)
    for end in range(n - 1, 0, -1):
        changed = False
        for i in range(end):
            if values[i] > values[i + 1]:
                values[i], values[i + 1] = values[i + 1], values[i]
                changed = True
        if not changed:
            break
    return values

def insertion_sort(values: list[T]) -> list[T]:
    for i in range(1, len(values)):
        item = values[i]
        j = i - 1
        while j >= 0 and values[j] > item:
            values[j + 1] = values[j]
            j -= 1
        values[j + 1] = item
    return values

def merge_sort(values: list[T]) -> list[T]:
    if len(values) < 2:
        return values
    middle = len(values) // 2
    left, right = merge_sort(values[:middle]), merge_sort(values[middle:])
    i = j = k = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            values[k], i = left[i], i + 1
        else:
            values[k], j = right[j], j + 1
        k += 1
    while i < len(left):
        values[k], i, k = left[i], i + 1, k + 1
    while j < len(right):
        values[k], j, k = right[j], j + 1, k + 1
    return values

def quick_sort(values: list[T], *, seed: int | None = None) -> list[T]:
    """Iterative randomized three-way quicksort; seed enables reproducibility."""
    rng = random.Random(seed)
    stack = [(0, len(values) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        pivot = values[rng.randint(lo, hi)]
        lt, i, gt = lo, lo, hi
        while i <= gt:
            if values[i] < pivot:
                values[lt], values[i] = values[i], values[lt]
                lt += 1; i += 1
            elif values[i] > pivot:
                values[i], values[gt] = values[gt], values[i]
                gt -= 1
            else:
                i += 1
        stack.append((lo, lt - 1)); stack.append((gt + 1, hi))
    return values

def heap_sort(values: list[T]) -> list[T]:
    n = len(values)
    def sift(root: int, end: int) -> None:
        while 2 * root + 1 < end:
            child = 2 * root + 1
            if child + 1 < end and values[child] < values[child + 1]:
                child += 1
            if values[root] >= values[child]:
                return
            values[root], values[child] = values[child], values[root]
            root = child
    for root in range(n // 2 - 1, -1, -1):
        sift(root, n)
    for end in range(n - 1, 0, -1):
        values[0], values[end] = values[end], values[0]
        sift(0, end)
    return values

SORTS = {"Bubble Sort": bubble_sort, "Insertion Sort": insertion_sort,
         "Merge Sort": merge_sort, "Quick Sort": quick_sort, "Heap Sort": heap_sort}
