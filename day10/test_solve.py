import networkx as nx
import pytest

from solve import broadcast, fewest_broadcasts, fewest_instructions, parse, parse_region, part1, part2

FIRST_REGION = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################
"""

SECOND_REGION = """\
#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################
"""

THIRD_REGION = """\
#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""

EXAMPLE = "\n".join([FIRST_REGION, SECOND_REGION, THIRD_REGION])


def test_parse_splits_regions():
    regions = parse(EXAMPLE)
    assert [len(region.robots) for region in regions] == [3, 4, 3]


@pytest.mark.parametrize(
    ("robot", "shelter", "instructions"),
    [
        ((1, 1), (5, 5), 8),  # DDDDRRRR
        ((1, 7), (5, 11), 8),  # RRRRDDDD
        ((1, 13), (5, 17), 12),  # DDDDRRUURRDD
    ],
)
def test_first_region_robot_paths(robot, shelter, instructions):
    region = parse_region(FIRST_REGION)
    assert nx.shortest_path_length(region.maze, robot, shelter) == instructions


@pytest.mark.parametrize(
    ("region_text", "instructions"),
    [(FIRST_REGION, 28), (SECOND_REGION, 36), (THIRD_REGION, 48)],
)
def test_fewest_instructions(region_text, instructions):
    assert fewest_instructions(parse_region(region_text)) == instructions


def test_part1_example():
    assert part1(parse(EXAMPLE)) == 48384


def test_robot_next_to_shelter():
    assert fewest_instructions(parse_region("#@S#")) == 1


def test_robots_in_a_corridor_do_not_cost_extra():
    # Front robot takes the far shelter, back robot the near one: 2 + 2.
    assert fewest_instructions(parse_region("#@@SS#")) == 4


def test_spare_shelters_are_ignored():
    assert fewest_instructions(parse_region("#S.@..S#")) == 2


def replay(region, instructions):
    """Where the robots end up after broadcasting `instructions` in order."""
    robots = tuple(region.robots)
    for direction in instructions:
        robots = broadcast(region, robots, direction)
    return robots


FIRST_REGION_SEQUENCE = "RRRRDLLLLDDDDRRUURRDD"


@pytest.mark.parametrize(
    ("instructions_sent", "robots"),
    [
        (1, ((1, 1), (1, 8), (1, 14))),
        (4, ((1, 1), (1, 11), (1, 17))),
        (5, ((2, 1), (2, 11), (1, 17))),  # middle robot slips down, others blocked
        (9, ((2, 1), (2, 11), (1, 13))),
        (13, ((5, 1), (5, 11), (5, 13))),
        (16, ((5, 3), (4, 11), (4, 15))),  # middle robot has left its shelter
        (21, ((5, 5), (5, 11), (5, 17))),
    ],
)
def test_first_region_broadcast_steps(instructions_sent, robots):
    region = parse_region(FIRST_REGION)
    assert replay(region, FIRST_REGION_SEQUENCE[:instructions_sent]) == robots


@pytest.mark.parametrize(
    ("region_text", "instructions"),
    [
        (FIRST_REGION, FIRST_REGION_SEQUENCE),
        (SECOND_REGION, "DDRRRRDDLLDRDRRR"),
        (THIRD_REGION, "RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD"),
    ],
)
def test_example_sequences_shelter_every_robot(region_text, instructions):
    region = parse_region(region_text)
    assert set(replay(region, instructions)) == set(region.shelters)


@pytest.mark.parametrize(
    ("region_text", "instructions"),
    [(FIRST_REGION, 21), (SECOND_REGION, 16), (THIRD_REGION, 34)],
)
def test_fewest_broadcasts(region_text, instructions):
    assert fewest_broadcasts(parse_region(region_text)) == instructions


def test_part2_example():
    assert part2(parse(EXAMPLE)) == 21 * 16 * 34


def test_single_robot_next_to_shelter():
    assert fewest_broadcasts(parse_region("#@S#")) == 1


def test_opposite_moves_can_never_shelter_both():
    # Each robot needs a move the other must not make.
    with pytest.raises(ValueError):
        fewest_broadcasts(parse_region("#@S#\n####\n#S@#"))
