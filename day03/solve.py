"""Day 3: Foggy Forest.

Part 1: count grid-aligned squares whose four corners are all trees.
Part 2: count squares at any rotation whose four corners are all trees.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from itertools import combinations
from pathlib import Path

import numpy as np

TREE = "#"
GROUND = "."
INPUT_PATH = Path(__file__).with_name("input.txt")

Point = tuple[int, int]


def parse_grid(text: str) -> np.ndarray:
    """Read the map into a boolean array where True marks a tree."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        empty_grid = np.zeros((0, 0), dtype=bool)
        return empty_grid

    unexpected = set("".join(lines)) - {TREE, GROUND}
    if unexpected:
        raise ValueError(f"unexpected map characters: {sorted(unexpected)}")

    widths = {len(line) for line in lines}
    if len(widths) != 1:
        raise ValueError(f"map rows have different widths: {sorted(widths)}")

    grid = np.array([[cell == TREE for cell in line] for line in lines], dtype=bool)
    return grid


def tree_points(grid: np.ndarray) -> set[Point]:
    """Coordinates of every tree in the map."""
    rows, columns = np.nonzero(grid)
    points = set(zip(rows.tolist(), columns.tolist()))
    return points


def count_squares_of_side(grid: np.ndarray, side: int) -> int:
    """Count squares of one side length whose sides follow the grid lines."""
    height, width = grid.shape

    # edge_pairs[r, c] is True when row r has trees at both c and c + side,
    # i.e. that row can be the top (or bottom) edge of such a square.
    edge_pairs = grid[:, : width - side] & grid[:, side:]

    # A square of this size has its top edge in row r and its bottom edge
    # in row r + side, so both rows need the same edge pair at column c.
    matching_rows = edge_pairs[: height - side] & edge_pairs[side:]

    square_count = int(matching_rows.sum())
    return square_count


def count_axis_aligned_squares(grid: np.ndarray) -> int:
    """Count squares whose sides follow the grid lines."""
    height, width = grid.shape
    square_count = sum(
        count_squares_of_side(grid, side) for side in range(1, min(height, width))
    )
    return square_count


def square_corners(first: Point, second: Point) -> tuple[Point, Point] | None:
    """Other two corners of the square with `first` and `second` as a diagonal."""
    first_row, first_column = first
    second_row, second_column = second

    rise = second_row - first_row
    run = second_column - first_column

    # Rotating the diagonal by 90 degrees and halving must land on lattice
    # points, which happens only when its row and column spans share parity.
    if rise % 2 != run % 2:
        return None

    row_sum = first_row + second_row
    column_sum = first_column + second_column
    corner_a = ((row_sum - run) // 2, (column_sum + rise) // 2)
    corner_b = ((row_sum + run) // 2, (column_sum - rise) // 2)
    corners = (corner_a, corner_b)
    return corners


def count_squares_any_rotation(points: set[Point]) -> int:
    """Count every square, at any rotation, whose four corners are in `points`."""
    complete_diagonals = 0

    for first, second in combinations(points, 2):
        corners = square_corners(first, second)
        if corners is None:
            continue
        if all(corner in points for corner in corners):
            complete_diagonals += 1

    # A square is found once for each of its two diagonals.
    square_count = complete_diagonals // 2
    return square_count


def part1(grid: np.ndarray) -> int:
    """Number of grid-aligned squares with a tree at every corner."""
    square_count = count_axis_aligned_squares(grid)
    return square_count


def part2(grid: np.ndarray) -> int:
    """Number of squares at any rotation with a tree at every corner."""
    points = tree_points(grid)
    square_count = count_squares_any_rotation(points)
    return square_count


def run_timed(solve_part: Callable[[np.ndarray], int], grid: np.ndarray) -> tuple[int, float]:
    """Run one part, returning its answer and its runtime in seconds."""
    started = time.perf_counter()
    answer = solve_part(grid)
    elapsed_seconds = time.perf_counter() - started
    result = (answer, elapsed_seconds)
    return result


def main() -> None:
    text = INPUT_PATH.read_text()
    if not text.strip():
        print(f"No input found in {INPUT_PATH}; add puzzle input before running.")
        return

    grid = parse_grid(text)
    answer1, part1_seconds = run_timed(part1, grid)
    answer2, part2_seconds = run_timed(part2, grid)

    print(f"Part 1: {answer1}  ({part1_seconds:.3f}s)")
    print(f"Part 2: {answer2}  ({part2_seconds:.3f}s)")


if __name__ == "__main__":
    main()
