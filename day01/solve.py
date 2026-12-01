"""Day 1: Dusty Shed.

Part 1: product of the three most common container IDs.
Part 2: product of the three least common container IDs.
"""

from __future__ import annotations

from collections import Counter
from math import prod
from pathlib import Path

N = 3
INPUT_PATH = Path(__file__).with_name("input.txt")


def count_ids(text: str) -> Counter[int]:
    counts = Counter(int(token) for token in text.split())
    # Fewer than N distinct IDs would silently yield a smaller product.
    if len(counts) < N:
        raise ValueError(f"need at least {N} distinct IDs; got {len(counts)}")
    return counts


def product_of_ids(counted_ids: list[tuple[int, int]]) -> int:
    output = prod(container_id for container_id, _ in counted_ids)
    return output


def part1(counts: Counter[int]) -> int:
    """Product of the three most common IDs."""
    prod_most_common = product_of_ids(counts.most_common(N))
    return prod_most_common


def part2(counts: Counter[int]) -> int:
    """Product of the three least common IDs."""
    # most_common() is sorted descending, so the last N are the rarest.
    prod_least_common = product_of_ids(counts.most_common()[-N:])
    return prod_least_common


def main() -> None:
    text = INPUT_PATH.read_text()
    if not text.strip():
        print(f"No input found in {INPUT_PATH}; add puzzle input before running.")
        return
    counts = count_ids(text)
    print(f"Part 1: {part1(counts)}")
    print(f"Part 2: {part2(counts)}")


if __name__ == "__main__":
    main()
