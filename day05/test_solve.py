"""Tests for day05, built from the examples in puzzle.md (no puzzle text copied here)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from solve import (
    BUTTON_TOKEN,
    Button,
    cap_button,
    parse_button,
    parse_input,
    part1,
    part2,
    reachable_numbers,
    reachable_numbers_any_presses,
)

PUZZLE_MD = Path(__file__).with_name("puzzle.md")
REACHABLE_LINE = re.compile(r"^(\d+):", re.MULTILINE)
SUM_MARKER = "The sum of all of these numbers"
EXAMPLE_SUM_PATTERN = re.compile(r"counting each distinct number only once\) is (\d+)")


@pytest.fixture
def puzzle_text() -> str:
    text = PUZZLE_MD.read_text()
    return text


def _example_buttons_line(text: str) -> str:
    for line in text.splitlines():
        tokens = BUTTON_TOKEN.findall(line)
        if len(tokens) >= 4 and "[9]" in tokens:
            return line
    raise AssertionError("Part-1 example buttons line not found in puzzle.md")


def _example_buttons(text: str) -> list[Button]:
    buttons_line = _example_buttons_line(text)
    buttons = parse_input(buttons_line)
    return buttons


def _example_reachable(text: str) -> set[int]:
    sum_index = text.find(SUM_MARKER)
    head = text if sum_index == -1 else text[:sum_index]
    numbers = [int(match) for match in REACHABLE_LINE.findall(head)]
    reachable = set(numbers)
    return reachable


def _example_sum(text: str) -> int:
    match = EXAMPLE_SUM_PATTERN.search(text)
    if match is None:
        raise AssertionError("Part-1 example sum not found in puzzle.md")
    total = int(match.group(1))
    return total


# --- Button semantics, each example taken from the puzzle text ---


def test_append_replaces_zero_then_appends_digits() -> None:
    button = parse_button("[3]")
    assert button(0) == 3
    assert button(3) == 33


def test_append_on_zero_replaces_with_button_digit_zero() -> None:
    button = parse_button("[0]")
    assert button(0) == 0
    assert button(9) == 90


def test_append_multidigit_appends_all_digits() -> None:
    button = parse_button("[11]")
    assert button(0) == 11
    assert button(9) == 911


def test_append_to_single_digit_makes_two_digits() -> None:
    button = parse_button("[9]")
    assert button(9) == 99


def test_multiply() -> None:
    button = parse_button("[*11]")
    assert button(123) == 1353


def test_multiply_leaves_zero_as_zero() -> None:
    button = parse_button("[*11]")
    assert button(0) == 0


def test_multiply_by_nine() -> None:
    button = parse_button("[*9]")
    assert button(9) == 81


def test_divide_floors() -> None:
    button = parse_button("[/7]")
    assert button(118) == 16
    assert button(16) == 2


def test_divide_exact() -> None:
    button = parse_button("[/2]")
    assert button(4) == 2


def test_divide_floors_down_not_toward_value() -> None:
    button = parse_button("[/2]")
    assert button(5) == 2


def test_divide_zero_stays_zero() -> None:
    button = parse_button("[/7]")
    assert button(0) == 0


def test_replace_all_instances() -> None:
    button = parse_button("[1->8]")
    assert button(101) == 808


def test_replace_every_occurrence() -> None:
    button = parse_button("[1->8]")
    assert button(111) == 888


def test_replace_zero_digit_on_zero() -> None:
    button = parse_button("[0->8]")
    assert button(0) == 8


def test_replace_no_occurrence_is_unchanged() -> None:
    button = parse_button("[1->8]")
    assert button(0) == 0
    assert button(234) == 234


def test_replace_zero_digit_inside_value() -> None:
    button = parse_button("[0->8]")
    assert button(100) == 188


def test_replace_can_produce_zero() -> None:
    button = parse_button("[1->0]")
    assert button(101) == 0


def test_replace_result_has_no_leading_zeros() -> None:
    # Chosen reading: result is re-parsed as an integer, so leading zeros drop.
    button = parse_button("[1->0]")
    assert button(100) == 0
    assert button(102) == 2


def test_oct_replaces_with_octal_digits_as_decimal() -> None:
    button = parse_button("[oct]")
    assert button(123) == 173


def test_oct_twice() -> None:
    button = parse_button("[oct]")
    once = button(123)
    assert button(once) == 255


def test_oct_zero_stays_zero() -> None:
    button = parse_button("[oct]")
    assert button(0) == 0


def test_oct_can_gain_digits() -> None:
    # Octal digits are reinterpreted as a decimal integer (8 -> octal "10" -> 10).
    button = parse_button("[oct]")
    assert button(8) == 10


def test_bksp_removes_rightmost_digit() -> None:
    button = parse_button("[bksp]")
    assert button(26) == 2


def test_bksp_single_digit_becomes_zero() -> None:
    button = parse_button("[bksp]")
    assert button(2) == 0


def test_bksp_zero_stays_zero() -> None:
    button = parse_button("[bksp]")
    assert button(0) == 0


def test_bksp_on_round_number() -> None:
    button = parse_button("[bksp]")
    assert button(100) == 10
    assert button(10) == 1


def test_bksp_repeatedly_reaches_zero() -> None:
    button = parse_button("[bksp]")
    value = 26
    for _press in range(3):
        value = button(value)
    assert value == 0


# --- Parsing ---


@pytest.mark.parametrize(
    ("token", "value", "expected"),
    [
        ("[9]", 3, 39),
        ("[*11]", 123, 1353),
        ("[/7]", 118, 16),
        ("[1->8]", 101, 808),
        ("[0->8]", 100, 188),
        ("[oct]", 123, 173),
        ("[bksp]", 26, 2),
        ("  [9]  ", 3, 39),
    ],
)
def test_parse_button_presses_as_described(token: str, value: int, expected: int) -> None:
    assert parse_button(token)(value) == expected


def test_parse_button_rejects_garbage() -> None:
    with pytest.raises(ValueError):
        parse_button("not a button")


def test_parse_input_skips_blank_lines() -> None:
    text = "[9]\n\n  \n[*9]\n[/2]\n"
    buttons = parse_input(text)
    assert [button(10) for button in buttons] == [109, 90, 5]


def test_parse_input_empty() -> None:
    assert parse_input("") == []


def test_parse_input_space_separated_on_one_line() -> None:
    # Real puzzle input: all buttons share a single line, space-separated.
    text = "[1->9] [7] [9] [*5] [bksp] [*9] [oct] [/3] [0->4]\n"
    buttons = parse_input(text)
    assert [button(10) for button in buttons] == [90, 107, 109, 50, 1, 90, 12, 3, 14]


def test_parse_input_mixed_lines_and_spacing() -> None:
    text = "[9]   [*9]\n[/2] [1->9]\n[oct][bksp]\n"
    buttons = parse_input(text)
    assert len(buttons) == 6


# --- Reachability bounds ---


def test_zero_presses_reaches_zero() -> None:
    assert reachable_numbers([], max_presses=3) == {0}


def test_no_buttons_only_reaches_zero() -> None:
    assert part1([]) == 0


def test_at_most_three_presses_inclusive() -> None:
    buttons = [parse_button("[9]")]
    assert reachable_numbers(buttons) == {0, 9, 99, 999}


def test_four_press_results_not_included() -> None:
    buttons = [parse_button("[9]")]
    assert 9999 not in reachable_numbers(buttons)
    assert part1(buttons) == 1107


def test_max_presses_parameter() -> None:
    buttons = [parse_button("[9]")]
    assert reachable_numbers(buttons, max_presses=1) == {0, 9}


def test_noop_presses_do_not_hide_reachable_values() -> None:
    # Pressing a button that changes nothing still consumes a press, but the
    # value is already reachable; nothing new is lost.
    buttons = [parse_button("[*1]")]
    assert reachable_numbers(buttons) == {0}


# --- Full Part-1 example from puzzle.md ---


def test_part1_example_reachable_set(puzzle_text: str) -> None:
    buttons = _example_buttons(puzzle_text)
    assert reachable_numbers(buttons) == _example_reachable(puzzle_text)


def test_part1_example_sum(puzzle_text: str) -> None:
    buttons = _example_buttons(puzzle_text)
    assert part1(buttons) == _example_sum(puzzle_text)


def test_part1_example_sum_is_4268(puzzle_text: str) -> None:
    assert _example_sum(puzzle_text) == 4268


# --- Part 2: four-digit screen, safety no-op, unlimited presses ---


def test_cap_allows_four_digit_result() -> None:
    button = parse_button("[*2]")
    assert cap_button(button)(4096) == 8192


def test_cap_blocks_result_exceeding_four_digits() -> None:
    # Puzzle example: 8192 with [*2] would be 16384; instead nothing happens.
    button = parse_button("[*2]")
    assert cap_button(button)(8192) == 8192


def test_cap_blocks_append_past_9999() -> None:
    button = parse_button("[9]")
    assert cap_button(button)(999) == 9999
    assert cap_button(button)(9999) == 9999


def test_cap_blocks_append_multidigit_past_9999() -> None:
    button = parse_button("[99]")
    assert cap_button(button)(99) == 9999
    assert cap_button(button)(999) == 999


def test_cap_blocks_multiply_on_max() -> None:
    button = parse_button("[*9]")
    assert cap_button(button)(9999) == 9999


def test_cap_blocks_replace_that_lengthens_digits() -> None:
    button = parse_button("[1->99]")
    assert cap_button(button)(11) == 9999
    assert cap_button(button)(111) == 111


def test_cap_blocks_oct_producing_five_digits() -> None:
    # oct(4096) -> "10000" (5 digits); oct(9999) -> "23417"; both exceed -> no-op.
    button = parse_button("[oct]")
    assert cap_button(button)(4096) == 4096
    assert cap_button(button)(9999) == 9999


def test_cap_allows_oct_four_digit_result() -> None:
    button = parse_button("[oct]")
    assert cap_button(button)(999) == 1747


def test_cap_leaves_reducing_buttons_unchanged() -> None:
    assert cap_button(parse_button("[/3]"))(9999) == 3333
    assert cap_button(parse_button("[bksp]"))(9999) == 999


def test_cap_noop_edge_does_not_lose_reachability() -> None:
    button = parse_button("[*2]")
    assert cap_button(button)(9999) == 9999


def test_unlimited_presses_four_press_results_now_count() -> None:
    buttons = [parse_button("[9]")]
    assert reachable_numbers(buttons, max_presses=3) == {0, 9, 99, 999}
    assert reachable_numbers_any_presses(buttons) == {0, 9, 99, 999, 9999}
    assert part2(buttons) == 0 + 9 + 99 + 999 + 9999


def test_unlimited_presses_no_buttons_only_zero() -> None:
    assert reachable_numbers_any_presses([]) == {0}
    assert part2([]) == 0


def test_four_digit_screen_bounds_value_space() -> None:
    reachable = reachable_numbers_any_presses([parse_button("[*9]"), parse_button("[9]")])
    assert reachable
    assert all(0 <= value <= 9999 for value in reachable)


# --- Full Part-2 example from puzzle.md ---


def test_part2_example_sum(puzzle_text: str) -> None:
    buttons = _example_buttons(puzzle_text)
    assert part2(buttons) == 35332647
