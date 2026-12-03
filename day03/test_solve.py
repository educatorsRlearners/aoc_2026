"""Tests for day03, built from the examples in puzzle.md (no puzzle text copied here)."""

from __future__ import annotations

import random
from pathlib import Path

import pytest

from solve import (
    count_axis_aligned_squares,
    count_squares_any_rotation,
    parse_grid,
    part1,
    part2,
    tree_points,
)

PUZZLE_MD = Path(__file__).with_name("puzzle.md")
PART_TWO_MARKER = "--- Part Two ---"

# Values stated in the puzzle text, in the order the maps appear.
PART1_COUNTS = [1, 1, 1, 1, 2, 2, 2, 2, 5, 30]
PART1_DIMENSIONS = [
    (5, 5),
    (4, 5),
    (6, 5),
    (5, 5),
    (4, 4),
    (5, 5),
    (7, 7),
    (5, 5),
    (5, 5),
    (5, 5),
]
PART2_COUNTS = [1, 1, 1, 1, 6, 6, 5, 196]
PART2_DIMENSIONS = [
    (5, 5),
    (5, 5),
    (5, 5),
    (7, 7),
    (7, 7),
    (7, 7),
    (5, 5),
    (7, 7),
]

# The maps are pasted back to back with no blank line between them, so the
# file gives no separator; the heights are the ones shown in the text.
PART1_HEIGHTS = [5, 4, 6, 5, 4, 5, 7, 5, 5, 5]
PART2_HEIGHTS = [5, 5, 5, 7, 7, 7, 5, 7]


def puzzle_sections() -> tuple[str, str]:
    whole_text = PUZZLE_MD.read_text()
    part1_text, part2_text = whole_text.split(PART_TWO_MARKER, 1)
    return part1_text, part2_text


def example_maps(section: str, heights: list[int]) -> list[list[str]]:
    """Recover the maps in one section, slicing its grid lines by known heights."""
    grid_lines = [
        line.strip()
        for line in section.splitlines()
        if line.strip() and set(line.strip()) <= {"#", "."}
    ]
    expected_lines = sum(heights)
    if len(grid_lines) != expected_lines:
        raise ValueError(f"expected {expected_lines} map lines, found {len(grid_lines)}")

    maps: list[list[str]] = []
    start = 0
    for height in heights:
        maps.append(grid_lines[start : start + height])
        start += height
    return maps


def part1_maps() -> list[list[str]]:
    part1_text, _ = puzzle_sections()
    return example_maps(part1_text, PART1_HEIGHTS)


def part2_maps() -> list[list[str]]:
    _, part2_text = puzzle_sections()
    return example_maps(part2_text, PART2_HEIGHTS)


def brute_force_axis_aligned(grid: list[str]) -> int:
    """Reference count: test every pair of trees in a row as a top edge."""
    height = len(grid)
    total = 0
    for top in range(height):
        tree_columns = [column for column, cell in enumerate(grid[top]) if cell == "#"]
        for index, left in enumerate(tree_columns):
            for right in tree_columns[index + 1 :]:
                side = right - left
                bottom = top + side
                if bottom >= height:
                    continue
                if grid[bottom][left] == "#" and grid[bottom][right] == "#":
                    total += 1
    return total


def brute_force_any_rotation(points: set[tuple[int, int]]) -> int:
    """Reference count: try every ordered pair as a side and rotate it 90 degrees."""
    total = 0
    for first_row, first_column in points:
        for second_row, second_column in points:
            if (first_row, first_column) == (second_row, second_column):
                continue
            rise = second_row - first_row
            run = second_column - first_column
            corner_a = (first_row - run, first_column + rise)
            corner_b = (second_row - run, second_column + rise)
            if corner_a in points and corner_b in points:
                total += 1
    # Each square is found once from each of its four sides.
    square_count = total // 4
    return square_count


def test_part1_example_dimensions() -> None:
    sizes = [(len(grid), len(grid[0])) for grid in part1_maps()]
    assert sizes == PART1_DIMENSIONS


def test_part1_example_counts() -> None:
    counts = [
        count_axis_aligned_squares(parse_grid("\n".join(grid))) for grid in part1_maps()
    ]
    assert counts == PART1_COUNTS


def test_part2_example_dimensions() -> None:
    sizes = [(len(grid), len(grid[0])) for grid in part2_maps()]
    assert sizes == PART2_DIMENSIONS


def test_part2_example_counts() -> None:
    counts = [part2(parse_grid("\n".join(grid))) for grid in part2_maps()]
    assert counts == PART2_COUNTS


def test_empty_map_has_no_squares() -> None:
    grid = parse_grid("")
    assert count_axis_aligned_squares(grid) == 0
    assert part2(grid) == 0


def test_single_tree_has_no_square() -> None:
    assert part2(parse_grid("#")) == 0


def test_tree_rectangle_is_not_a_square() -> None:
    assert part2(parse_grid("##.\n...\n##.")) == 0


def test_full_two_by_two_grid() -> None:
    assert part2(parse_grid("##\n##")) == 1


def test_full_five_by_five_grid_counts_all_rotations() -> None:
    grid = parse_grid("\n".join(["#####"] * 5))
    assert part2(grid) == 50


def test_full_seven_by_seven_grid_counts_all_rotations() -> None:
    grid = parse_grid("\n".join(["#######"] * 7))
    assert part2(grid) == 196


def test_rotated_square_with_integer_corners() -> None:
    points = {(10, 10), (11, 12), (8, 11), (9, 13)}
    assert count_squares_any_rotation(points) == 1


def test_blank_lines_are_ignored() -> None:
    assert parse_grid("\n##\n\n##\n").tolist() == [[True, True], [True, True]]


def test_unexpected_characters_are_rejected() -> None:
    with pytest.raises(ValueError, match="unexpected map characters"):
        parse_grid("#?.")


def test_ragged_map_is_rejected() -> None:
    with pytest.raises(ValueError, match="different widths"):
        parse_grid("###\n##")


def test_part1_wraps_the_count() -> None:
    assert part1(parse_grid("##\n##")) == 1


def random_maps(count: int, seed: int) -> list[list[str]]:
    rng = random.Random(seed)
    maps = []
    for _ in range(count):
        height = rng.randint(1, 7)
        width = rng.randint(1, 7)
        density = rng.random()
        maps.append(
            [
                "".join("#" if rng.random() < density else "." for _ in range(width))
                for _ in range(height)
            ]
        )
    return maps


def test_axis_aligned_count_matches_brute_force_on_random_grids() -> None:
    for grid in random_maps(300, seed=20261203):
        text = "\n".join(grid)
        assert count_axis_aligned_squares(parse_grid(text)) == brute_force_axis_aligned(grid), text


def test_any_rotation_count_matches_brute_force_on_random_grids() -> None:
    for grid in random_maps(300, seed=20261204):
        text = "\n".join(grid)
        points = tree_points(parse_grid(text))
        assert count_squares_any_rotation(points) == brute_force_any_rotation(points), text
