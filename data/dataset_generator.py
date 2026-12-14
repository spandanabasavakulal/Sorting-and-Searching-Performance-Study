"""Reproducible integer dataset generation."""
import numpy as np

PATTERNS = ("Random", "Sorted", "Reverse-sorted")

def generate_dataset(size: int, pattern: str, seed: int = 42) -> list[int]:
    if size < 0:
        raise ValueError("size must be non-negative")
    if pattern not in PATTERNS:
        raise ValueError(f"pattern must be one of {PATTERNS}")
    values = np.random.default_rng(seed).integers(0, max(1, size * 10), size=size).tolist()
    if pattern == "Sorted":
        values.sort()
    elif pattern == "Reverse-sorted":
        values.sort(reverse=True)
    return values
