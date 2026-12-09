"""Day 8: Word Pass.

The big idea: start with a short word (the seed) and keep gluing letters onto
the end of it until it is long enough to contain the password.

Part 1 does exactly that: it builds the long word, then reads the password.

Part 2 puts the password about 100 trillion letters along, which is far too
long to build. But every letter that gets glued on is a copy of an earlier
letter, so instead we trace each password letter back to where it was copied
from, until we land inside the seed.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass
from math import isqrt
from pathlib import Path

INPUT_PATH = Path(__file__).with_name("input.txt")

# Part 2: the Elves' new security rule moves the password this far along.
PART2_START_OFFSET = 100_000_000_000_000


@dataclass(frozen=True)
class Parameters:
    """The three things the Elves give us."""

    seed: str
    password_start: int  # counts from 1, like the puzzle: 1 is the first letter
    password_length: int


def find_text(pattern: str, text: str) -> str:
    """Return the piece of `text` that sits in the brackets of `pattern`."""
    match = re.search(pattern, text)
    if match is None:
        raise ValueError(f"Could not find {pattern!r} in the input")
    found = match.group(1)
    return found


def parse(text: str) -> Parameters:
    seed = find_text(r"Seed: (\w+)", text)
    password_start = int(find_text(r"Password start: (\d+)", text))
    password_length = int(find_text(r"Password length: (\d+)", text))
    parameters = Parameters(seed, password_start, password_length)
    return parameters


def do_step(letters: str, step_number: int) -> str:
    """Do one step: copy some letters, flip them around, stick them on the end.

    Step N copies N letters, beginning with the Nth letter.
    Example, step 3 on "abcdeacb": starting at the 3rd letter we copy 3
    letters, "cde", flip them to "edc", and add them to get "abcdeacbedc".

    Python counts from 0, but the puzzle counts from 1, so we subtract 1.
    """
    first_index = step_number - 1
    end_index = first_index + step_number
    letters_to_copy = letters[first_index:end_index]
    flipped = letters_to_copy[::-1]
    longer_letters = letters + flipped
    return longer_letters


def grow_until_long_enough(seed: str, needed_length: int) -> str:
    """Keep doing steps (1, 2, 3, ...) until we have at least `needed_length` letters."""
    letters = seed
    step_number = 1
    while len(letters) < needed_length:
        letters = do_step(letters, step_number)
        step_number += 1
    return letters


def part1(parameters: Parameters) -> str:
    # The password's last letter is its start plus (length - 1) more letters.
    last_position = parameters.password_start + parameters.password_length - 1
    letters = grow_until_long_enough(parameters.seed, last_position)

    first_index = parameters.password_start - 1  # 1-counting -> 0-counting
    password = letters[first_index:last_position]
    return password


def triangle_number(n: int) -> int:
    """1 + 2 + ... + n. Step N adds N letters, so n steps add this many."""
    total = n * (n + 1) // 2
    return total


def steps_to_add(letters: int) -> int:
    """The fewest steps that add at least `letters` letters (letters >= 1).

    This inverts triangle_number: the smallest n with n * (n + 1) / 2 >= letters.
    """
    steps = (isqrt(8 * letters - 7) + 1) // 2
    return steps


def letter_at(seed: str, position: int) -> str:
    """Find the letter at `position` (counting from 1) without building the string.

    Every letter added by a step is a copy of a letter that was already there.
    So we work out which step added it, find the letter it was copied from
    (always earlier in the string), and repeat until we land inside the seed.
    """
    while position > len(seed):
        step = steps_to_add(position - len(seed))
        length_after_step = len(seed) + triangle_number(step)
        # The copy was flipped, so count backwards from the end of the new letters.
        places_from_end = length_after_step - position
        # Step N copied the letters starting at position N, so the last new
        # letter is a copy of position N, the one before it of N + 1, and so on.
        position = step + places_from_end
    letter = seed[position - 1]
    return letter


def part2(parameters: Parameters) -> str:
    first_position = parameters.password_start + PART2_START_OFFSET
    positions = range(first_position, first_position + parameters.password_length)
    password = "".join(letter_at(parameters.seed, position) for position in positions)
    return password


def main() -> None:
    parameters = parse(INPUT_PATH.read_text())
    started = time.perf_counter()
    answer = part1(parameters)
    elapsed = time.perf_counter() - started
    print(f"Part 1: {answer} ({elapsed:.3f}s)")

    started = time.perf_counter()
    answer = part2(parameters)
    elapsed = time.perf_counter() - started
    print(f"Part 2: {answer} ({elapsed:.3f}s)")


if __name__ == "__main__":
    main()
