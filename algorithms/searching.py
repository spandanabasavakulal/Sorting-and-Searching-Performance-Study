"""Searching algorithms; binary_search assumes ascending input."""
from typing import Sequence, TypeVar
T = TypeVar("T")

def linear_search(values: Sequence[T], target: T) -> int:
    for i, value in enumerate(values):
        if value == target:
            return i
    return -1

def binary_search(values: Sequence[T], target: T) -> int:
    low, high = 0, len(values) - 1
    while low <= high:
        mid = (low + high) // 2
        if values[mid] == target:
            return mid
        if values[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1

SEARCHES = {"Linear Search": linear_search, "Binary Search": binary_search}
