from solve import parse, part1, part2, print_time, redraw, repaired_board, single_loop

SMALL_EXAMPLE = """\
...#..
......
F...F.
L..7..
......
...#..
"""

SMALL_REPAIRED = """\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
"""

TINY_EXAMPLE = """\
F-7
|#|
L-J
"""

LARGE_EXAMPLE = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""

LARGE_REPAIRED = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
"""


def test_small_example_deductions():
    assert repaired_board(parse(SMALL_EXAMPLE)) == parse(SMALL_REPAIRED)


def test_small_example_print_time():
    assert part1(parse(SMALL_EXAMPLE)) == 290521


def test_tiny_example_print_time():
    assert part1(parse(TINY_EXAMPLE)) == 50104


def test_large_example_deductions():
    assert repaired_board(parse(LARGE_EXAMPLE)) == parse(LARGE_REPAIRED)


def test_large_example_print_time():
    assert part1(parse(LARGE_EXAMPLE)) == 1853455


def test_obstruction_only_board_costs_nothing():
    assert part1(parse("#")) == 0


def test_position_factor_example():
    assert print_time("J", 25, 2) == 13 * 2026


SMALL_LOOP = """\
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
"""

LARGE_LOOP = """\
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
"""


def test_small_example_single_loop():
    board = parse(SMALL_EXAMPLE)
    assert redraw(board, single_loop(board)) == parse(SMALL_LOOP)


def test_small_example_part2():
    assert part2(parse(SMALL_EXAMPLE)) == 662985


def test_large_example_single_loop():
    board = parse(LARGE_EXAMPLE)
    assert redraw(board, single_loop(board)) == parse(LARGE_LOOP)


def test_large_example_part2():
    assert part2(parse(LARGE_EXAMPLE)) == 2663193




def gauss_progression(n:int) -> int:
    return (n * (n + 1)) // 2

print(gauss_progression(10))