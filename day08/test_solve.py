import pytest

from day08.solve import (
    Parameters,
    do_step,
    grow_until_long_enough,
    letter_at,
    part1,
    part2,
    parse,
    steps_to_add,
    triangle_number,
)

SEED = "abcde"

STEPS = [
    "abcdea",
    "abcdeacb",
    "abcdeacbedc",
    "abcdeacbedccaed",
    "abcdeacbedccaedebcae",
    "abcdeacbedccaedebcaecdebca",
    "abcdeacbedccaedebcaecdebcaaccdebc",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc",
]


def test_each_step_matches_example():
    letters = SEED
    for n, expected in enumerate(STEPS, start=1):
        letters = do_step(letters, n)
        assert letters == expected


def test_extend_stops_once_long_enough():
    assert grow_until_long_enough(SEED, 67) == STEPS[-1]
    assert grow_until_long_enough(SEED, 60) == STEPS[-2]


def test_parse():
    text = "Seed: abcde\nPassword start: 60\nPassword length: 8\n"
    assert parse(text) == Parameters("abcde", 60, 8)


def test_part1_example():
    assert part1(Parameters(SEED, 60, 8)) == "dceacbed"


def test_password_inside_seed():
    assert part1(Parameters(SEED, 2, 3)) == "bcd"


def test_letter_at_matches_the_grown_string():
    grown = STEPS[-1]
    for position, expected in enumerate(grown, start=1):
        assert letter_at(SEED, position) == expected


def test_letter_at_matches_a_longer_grown_string_for_another_seed():
    grown = grow_until_long_enough("cdnbhrvq", 5000)
    for position, expected in enumerate(grown, start=1):
        assert letter_at("cdnbhrvq", position) == expected


def test_part2_example():
    assert part2(Parameters(SEED, 60, 8)) == "edebcaac"


def test_triangle_number():
    assert [triangle_number(n) for n in range(5)] == [0, 1, 3, 6, 10]


def test_steps_to_add_is_the_smallest_step_count_that_is_enough():
    for letters in range(1, 500):
        steps = steps_to_add(letters)
        assert triangle_number(steps) >= letters
        assert triangle_number(steps - 1) < letters
