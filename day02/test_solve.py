"""Tests for day02, built from the examples in puzzle.md."""
from __future__ import annotations

import pytest

from solve import (
    distance_to_next,
    parse_program,
    part1,
    part2,
    rearrange_for_longest_travel,
    travel_distances,
)


def test_example_step_by_step_distances() -> None:
    assert travel_distances("obbvb") == [1, 3, 6, 1, 5]


def test_example_total() -> None:
    assert part1("obbvb") == 16


def test_example_in_order_program() -> None:
    assert part1("roygbv") == 11


def test_example_reverse_program() -> None:
    assert part1("vbgyor") == 30


def test_example_same_color_repeated() -> None:
    assert part1("vvvvvv") == 35


def test_same_color_is_a_full_lap() -> None:
    assert distance_to_next("r", "r") == 6


def test_wraps_around_the_cycle() -> None:
    assert distance_to_next("v", "r") == 1


def test_empty_program_travels_nothing() -> None:
    assert part1("") == 0


def test_parse_ignores_whitespace() -> None:
    assert parse_program(" obb\nvb\n") == "obbvb"


def test_parse_rejects_unknown_colors() -> None:
    with pytest.raises(ValueError, match="unknown waypoint colors"):
        parse_program("obx")


def test_part2_example_rearrangement() -> None:
    assert rearrange_for_longest_travel("rybryb") == "rrbbyy"


def test_part2_example_total() -> None:
    assert part2("rybryb") == 32


def test_part2_example_rearrangement_with_repeats() -> None:
    assert rearrange_for_longest_travel("vrvbvg") == "rvvvbg"


def test_part2_example_total_with_repeats() -> None:
    assert part2("vrvbvg") == 33


def test_part2_example_mixed_colors() -> None:
    assert part2("groovyyoyo") == 55


def test_part2_example_repeating_cycle() -> None:
    assert part2("roygbvroygbvroygbv") == 103


def test_part2_rearrangement_keeps_the_same_colors() -> None:
    assert sorted(rearrange_for_longest_travel("groovyyoyo")) == sorted("groovyyoyo")


def test_part2_empty_program_travels_nothing() -> None:
    assert part2("") == 0
