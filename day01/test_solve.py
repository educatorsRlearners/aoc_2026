"""Tests for day01, built from the example in puzzle.md (no puzzle text copied here)."""
from __future__ import annotations

from pathlib import Path

import pytest

from solve import N, count_ids, part1, part2

PUZZLE_MD = Path(__file__).with_name("puzzle.md")

# Values stated in the puzzle's example.
EXAMPLE_TOP_THREE = {43, 57, 76}
EXAMPLE_PRODUCT = 186276
EXAMPLE_LEAST_THREE = {45, 78, 55}
EXAMPLE_LEAST_PRODUCT = 193050


def example_text_from_puzzle() -> str:
    """Longest contiguous run of integer-only lines in puzzle.md."""
    runs: list[list[str]] = []
    current: list[str] = []
    for line in PUZZLE_MD.read_text().splitlines():
        stripped = line.strip()
        if stripped.isdigit():
            current.append(stripped)
        elif current:
            runs.append(current)
            current = []
    if current:
        runs.append(current)
    return "\n".join(max(runs, key=len))


def test_example_three_most_common() -> None:
    top = {i for i, _ in count_ids(example_text_from_puzzle()).most_common(3)}
    assert top == EXAMPLE_TOP_THREE


def test_example_part1_product() -> None:
    assert part1(count_ids(example_text_from_puzzle())) == EXAMPLE_PRODUCT


def test_example_three_least_common() -> None:
    least = {i for i, _ in count_ids(example_text_from_puzzle()).most_common()[-N:]}
    assert least == EXAMPLE_LEAST_THREE


def test_example_part2_product() -> None:
    assert part2(count_ids(example_text_from_puzzle())) == EXAMPLE_LEAST_PRODUCT


def test_three_most_common_multiplied() -> None:
    assert part1(count_ids("8 8 8 8 6 6 6 4 4 2")) == 8 * 6 * 4


def test_three_least_common_multiplied() -> None:
    assert part2(count_ids("8 8 8 8 6 6 6 4 4 2")) == 2 * 4 * 6


def test_blank_lines_and_extra_whitespace_ignored() -> None:
    text = "  8 8\n\n8   8\n6 6 6\n  4 4  \n2\n"
    counts = count_ids(text)
    assert part1(counts) == 8 * 6 * 4
    assert part2(counts) == 2 * 4 * 6


def test_fewer_than_three_distinct_ids_raises() -> None:
    with pytest.raises(ValueError, match="at least 3 distinct IDs"):
        count_ids("5 5 5 5 9")
