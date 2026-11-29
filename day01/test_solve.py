from solve import dial_positions, parse_rotations, part1

EXAMPLE = """\
L68
L30
R48
L5
R60
L55
L1
L99
R14
L82
"""


def test_parse_rotations():
    assert parse_rotations("L68\nR48\n") == [-68, 48]


def test_example_positions():
    assert dial_positions(parse_rotations(EXAMPLE)) == [82, 52, 0, 95, 55, 0, 99, 0, 14, 32]


def test_wraps_both_ways():
    assert dial_positions([-60, 10]) == [90, 0]


def test_part1_example():
    assert part1(EXAMPLE) == 3
