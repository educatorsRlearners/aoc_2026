"""Day 2: Fulminating Farmland.

Part 1: total distance a robot travels following a program of waypoint colors.
Part 2: the same, after rearranging the program so each move is as long as possible.
"""

from __future__ import annotations

from pathlib import Path

WAYPOINT_CYCLE = "roygbv"
CYCLE_LENGTH = len(WAYPOINT_CYCLE)
INPUT_PATH = Path(__file__).with_name("input.txt")


def parse_program(text: str) -> str:
    program = "".join(text.split())
    unknown_colors = set(program) - set(WAYPOINT_CYCLE)
    if unknown_colors:
        raise ValueError(f"unknown waypoint colors: {sorted(unknown_colors)}")
    return program


def distance_to_next(current_color: str, target_color: str) -> int:
    """Steps from current to the *next* target waypoint; a full lap if already on it."""
    # Each color's position in the repeating "roygbv" pattern (r=0, o=1, ... v=5).
    current_index = WAYPOINT_CYCLE.index(current_color)
    target_index = WAYPOINT_CYCLE.index(target_color)

    # Steps forward to reach the target. The modulo wraps around the end of the
    # pattern: from v (5) to r (0), 0 - 5 = -5, and -5 % 6 = 1, because the pattern
    # restarts right after v. The result is 0 only when both colors are the same.
    steps_forward = (target_index - current_index) % CYCLE_LENGTH

    # The robot goes to the *next* waypoint of the color, so it never stays put.
    # 0 is falsy, so `or` swaps it for a full lap of 6. Any other value (1 to 5)
    # is already the right distance and is kept as is.
    distance = steps_forward or CYCLE_LENGTH
    return distance


def travel_distances(program: str) -> list[int]:
    """Distance travelled for each instruction, starting from a red waypoint."""
    # One distance per instruction, in the order the robot follows them.
    distances = []

    # The robot starts on a red waypoint, which is the first color in the cycle.
    current_color = WAYPOINT_CYCLE[0]

    for target_color in program:
        # Distance from where the robot is now to the next waypoint of the
        # instructed color.
        distances.append(distance_to_next(current_color, target_color))

        # After the move the robot sits on the target color, so that color is
        # the starting point for the next instruction.
        current_color = target_color

    return distances


def part1(program: str) -> int:
    """Total distance travelled by the program."""
    total_distance = sum(travel_distances(program))
    return total_distance


def longest_move_rank(color: str) -> int:
    """Place of a color in the longest-travel order from red: r, v, b, g, y, o."""
    # From any color the longest move is to that same color (6), then the one just
    # before it in the cycle (5), and so on. Starting on red, that is r, v, b, g, y, o.
    #   - WAYPOINT_CYCLE.index(color) is the color's position in "roygbv".
    #   - Negating it makes the order run backwards through the cycle.
    #   - % CYCLE_LENGTH wraps the negative numbers back into 0..5, which puts
    #     red first (0) and then v=1, b=2, g=3, y=4, o=5.
    position_in_cycle = WAYPOINT_CYCLE.index(color)
    rank = (-position_in_cycle) % CYCLE_LENGTH
    return rank


def rearrange_for_longest_travel(program: str) -> str:
    """Reorder the program so every move is as long as the remaining colors allow."""
    # sorted() is stable and keeps equal keys together, so repeated colors end up
    # side by side.
    rearranged_colors = sorted(program, key=longest_move_rank)

    # sorted() returns a list of single characters; join them back into a string.
    rearranged_program = "".join(rearranged_colors)
    return rearranged_program


def part2(program: str) -> int:
    """Total distance travelled once the program is rearranged to go as far as possible."""
    # Reorder the instructions first so that every move is as long as possible.
    rearranged_program = rearrange_for_longest_travel(program)

    # Once reordered, the robot just follows the program like in Part 1, so the
    # same distance calculation gives the total.
    total_distance = part1(rearranged_program)
    return total_distance


def main() -> None:
    text = INPUT_PATH.read_text()
    if not text.strip():
        print(f"No input found in {INPUT_PATH}; add puzzle input before running.")
        return
    program = parse_program(text)
    print(f"Part 1: {part1(program)}")
    print(f"Part 2: {part2(program)}")


if __name__ == "__main__":
    main()
