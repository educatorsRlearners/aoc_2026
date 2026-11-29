from pathlib import Path
from time import perf_counter

DIAL_SIZE = 100
START_POSITION = 50


def parse_rotations(text: str) -> list[int]:
    """Signed distances: negative for left, positive for right."""
    sign_by_direction = {"L": -1, "R": 1}
    return [
        sign_by_direction[line[0]] * int(line[1:])
        for line in text.split()
    ]


def dial_positions(rotations: list[int]) -> list[int]:
    """Position after each rotation, excluding the starting position."""
    position = START_POSITION
    positions = []
    for rotation in rotations:
        position = (position + rotation) % DIAL_SIZE
        positions.append(position)
    return positions


def part1(text: str) -> int:
    return dial_positions(parse_rotations(text)).count(0)


def part2(text: str) -> int:
    raise NotImplementedError("Part 2 is not unlocked yet")


if __name__ == "__main__":
    puzzle_input = (Path(__file__).parent / "input.txt").read_text()
    start = perf_counter()
    print(f"Part 1: {part1(puzzle_input)} ({perf_counter() - start:.4f}s)")
