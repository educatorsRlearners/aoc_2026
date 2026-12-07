"""Tests for day07, built from the example in puzzle.md (no puzzle text copied here)."""

from __future__ import annotations

from fractions import Fraction

import pytest

from solve import format_point, locate, parse_instructions, part1, part2

EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""


def point(x: int, y: int) -> tuple[Fraction, Fraction]:
    return (Fraction(x), Fraction(y))


@pytest.fixture
def instructions():
    return parse_instructions(EXAMPLE)


def test_parse_keeps_every_named_location(instructions):
    assert {instruction.name for instruction in instructions} == {"A", "B", "C", "D", "E", "F", "G", "SHOVEL"}


def test_offset_location(instructions):
    assert locate(instructions, "B") == point(10623, 13546)


def test_midpoint_location(instructions):
    assert locate(instructions, "D") == point(10501, 13717)


def test_offset_from_midpoint(instructions):
    assert locate(instructions, "C") == point(10410, 13777)


def test_shovel(instructions):
    assert locate(instructions, "SHOVEL") == point(10185, 13797)


def test_part1_example(instructions):
    assert part1(instructions) == "10185,13797"


def test_unresolvable_unrelated_location_is_ignored(instructions):
    # G depends on H, which is never defined; the SHOVEL must not need it.
    assert "H" not in {instruction.name for instruction in instructions}
    assert part1(instructions) == "10185,13797"


def test_single_absolute_location():
    assert locate(parse_instructions("SHOVEL is at -3,4"), "SHOVEL") == point(-3, 4)


def test_instruction_order_does_not_matter():
    lines = ["SHOVEL is +1,+1 from A", "A is at 0,0"]
    assert part1(parse_instructions("\n".join(lines))) == "1,1"
    assert part1(parse_instructions("\n".join(reversed(lines)))) == "1,1"


def test_odd_midpoint_is_not_truncated():
    text = "A is at 0,0\nB is at 1,1\nSHOVEL is between A and B"
    assert locate(parse_instructions(text), "SHOVEL") == (Fraction(1, 2), Fraction(1, 2))
    assert part1(parse_instructions(text)) == "0.5,0.5"


def test_format_point_whole_numbers():
    assert format_point(point(5, -7)) == "5,-7"


def test_part2_finds_x_not_shovel(instructions):
    # Same example locations, plus an X defined relative to the SHOVEL.
    with_x = parse_instructions(EXAMPLE + "\nX is -185,+3 from SHOVEL")
    assert part2(with_x) == "10000,13800"
    assert part1(with_x) == "10185,13797"


def test_offset_works_backwards_to_place_its_origin():
    text = "A is at 10,10\nA is +2,+3 from SHOVEL"
    assert part1(parse_instructions(text)) == "8,7"


def test_midpoint_works_backwards_to_place_an_end():
    text = "M is at 5,5\nE is at 8,2\nM is between SHOVEL and E"
    assert part1(parse_instructions(text)) == "2,8"


def test_two_locations_at_the_same_offset_from_an_unknown_share_a_position():
    text = "DHM is at 100,200\nDHM is +29,-104 from BJHC\nX is +29,-104 from BJHC"
    assert part2(parse_instructions(text)) == "100,200"


def test_repeated_name_adds_a_fact_instead_of_replacing_the_first():
    text = "A is at 1,1\nSHOVEL is +1,+1 from A\nSHOVEL is +0,+0 from B\nB is at 2,2"
    assert part1(parse_instructions(text)) == "2,2"


def test_contradicting_instructions_raise():
    text = "SHOVEL is at 1,1\nSHOVEL is at 2,2"
    with pytest.raises(ValueError, match="contradict"):
        part1(parse_instructions(text))


def test_underdetermined_location_raises():
    text = "A is at 0,0\nSHOVEL is +1,+1 from B"
    with pytest.raises(ValueError, match="pin down"):
        part1(parse_instructions(text))
