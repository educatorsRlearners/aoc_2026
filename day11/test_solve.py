import pytest

from solve import (
    ADD,
    SUBTRACT_FROM_CONSTANT,
    Instruction,
    count_values,
    merge_intervals,
    parse,
    parse_instruction,
    part1,
    part2,
    preimages,
)

EXAMPLE = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""


def test_parse_example_has_every_instruction():
    instructions = parse(EXAMPLE)
    assert len(instructions) == 12


def test_parse_add_instruction():
    instruction = parse_instruction("acc = acc + -3")
    assert instruction == Instruction(ADD, -3)


def test_parse_subtract_instruction():
    instruction = parse_instruction("acc = 93 - acc")
    assert instruction == Instruction(SUBTRACT_FROM_CONSTANT, 93)


def test_parse_conditional_instruction():
    instruction = parse_instruction("acc = 2109 - acc if acc > 1055")
    assert instruction == Instruction(SUBTRACT_FROM_CONSTANT, 2109, ">", 1055)


def test_add_and_subtract_from_text():
    # 11 + -3 = 8, then 93 - 8 = 85.
    first = parse_instruction("acc = acc + -3")
    second = parse_instruction("acc = 93 - acc")
    accumulator = first.apply(11)
    assert accumulator == 8
    assert second.apply(accumulator) == 85


def test_condition_runs_when_accumulator_is_below():
    instruction = parse_instruction("acc = acc + 10 if acc < 100")
    assert instruction.apply(90) == 100
    assert instruction.applies(90)


def test_condition_does_not_run_once_accumulator_reaches_limit():
    instruction = parse_instruction("acc = acc + 10 if acc < 100")
    accumulator = instruction.apply(90)
    if instruction.applies(accumulator):
        accumulator = instruction.apply(accumulator)
    assert accumulator == 100


def test_conditions_are_strict_at_the_boundary():
    below = parse_instruction("acc = acc + 1 if acc < 100")
    above = parse_instruction("acc = acc + 1 if acc > 100")
    assert not below.applies(100)
    assert not above.applies(100)


def test_part1_example():
    assert part1(parse(EXAMPLE)) == 3545


def test_parse_rejects_unknown_instruction():
    with pytest.raises(ValueError):
        parse_instruction("acc = acc * 2")


def test_preimage_of_unconditional_add():
    instruction = parse_instruction("acc = acc + -3")
    assert preimages([instruction], 85) == [(88, 88)]


def test_preimage_of_unconditional_subtract():
    instruction = parse_instruction("acc = 93 - acc")
    assert preimages([instruction], 85) == [(8, 8)]


def test_instruction_can_run_or_be_skipped_for_the_same_target():
    # 90 + 10 runs (90 < 100), and 100 is skipped (100 < 100 is false).
    instruction = parse_instruction("acc = acc + 10 if acc < 100")
    assert preimages([instruction], 100) == [(90, 90), (100, 100)]


def test_merge_intervals_joins_touching_and_overlapping():
    merged = merge_intervals([(5, 7), (1, 2), (2, 4), (9, 9)])
    assert merged == [(1, 7), (9, 9)]


def test_count_values_adds_interval_lengths():
    assert count_values([(1, 3), (10, 10)]) == 4


EXAMPLE_LOCATION_IDS = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
]


def test_part2_example_lists_every_location_id():
    intervals = preimages(parse(EXAMPLE), 2026)
    location_ids = [
        location for lo, hi in intervals for location in range(lo, hi + 1)
    ]
    assert location_ids == EXAMPLE_LOCATION_IDS


def test_part2_example():
    assert part2(parse(EXAMPLE)) == 40
