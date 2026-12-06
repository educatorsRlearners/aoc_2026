"""Day 5: Rhythmic Factory.

A microwave screen shows an integer, starting at 0; buttons from the puzzle
input mutate it. Button kinds:

- ``[A]``: append A's digits; a current value of exactly 0 is replaced with A.
- ``[*A]``: multiply the value by A.
- ``[/A]``: floor-divide the value by A.
- ``[A->B]``: replace all instances of A with B in the digit string, re-parsed
  as an integer (no leading zeros).
- ``[oct]``: replace the value with its octal digits, reinterpreted as decimal.
- ``[bksp]``: remove the rightmost digit; a single digit becomes 0.

Part 1: sum every distinct number reachable in at most three button presses.

Part 2: same buttons and semantics, no press limit, four-digit screen
(0..9999); any button that would exceed four digits does nothing; sum every
distinct reachable number.

Reachability is a breadth-first search over displayed values, where each button
press moves from one value to the next.
"""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from functools import partial
from pathlib import Path

MAX_PRESSES = 3
START_VALUE = 0
MAX_DIGITS = 4
INPUT_PATH = Path(__file__).with_name("input.txt")

# A button is the function that maps the displayed value to the value after one press.
Button = Callable[[int], int]

# Puzzle-input syntax: each `[...]` is one button token; `body` is inside the brackets.
BUTTON_PATTERN = re.compile(r"\[(?P<body>[^\]]*)\]")
BUTTON_TOKEN = re.compile(r"\[[^\]]+\]")


def _append_digits(appended: int, value: int) -> int:
    # A displayed 0 is replaced outright rather than prefixed ("0" + digits).
    if value == 0:
        return appended
    combined = f"{value}{appended}"
    result = int(combined)
    return result


def _multiply(factor: int, value: int) -> int:
    result = value * factor
    return result


def _divide(divisor: int, value: int) -> int:
    result = value // divisor
    return result


def _replace_digits(old: int, new: int, value: int) -> int:
    # Re-parse as an integer so any leading zeros introduced are dropped.
    replaced = str(value).replace(str(old), str(new))
    result = int(replaced)
    return result


def _to_octal_digits(value: int) -> int:
    # Octal digits are re-read as a decimal integer, e.g. 8 -> "10" -> 10.
    octal_digits = f"{value:o}"
    result = int(octal_digits)
    return result


def _backspace(value: int) -> int:
    # Remove the rightmost digit; a single digit becomes 0.
    result = value // 10
    return result


# Each rule maps a button body to a press function; the integers captured by the
# pattern are bound, in order, as that function's leading arguments.
BUTTON_RULES: list[tuple[re.Pattern[str], Callable[..., int]]] = [
    (re.compile(r"oct"), _to_octal_digits),
    (re.compile(r"bksp"), _backspace),
    (re.compile(r"(\d+)->(\d+)"), _replace_digits),
    (re.compile(r"\*(\d+)"), _multiply),
    (re.compile(r"/(\d+)"), _divide),
    (re.compile(r"(\d+)"), _append_digits),
]


def parse_button(line: str) -> Button:
    """Parse one `[...]` line into the function that presses it."""
    match = BUTTON_PATTERN.fullmatch(line.strip())
    if match is None:
        raise ValueError(f"unrecognized button line: {line!r}")
    body = match.group("body").strip()
    for pattern, press in BUTTON_RULES:
        body_match = pattern.fullmatch(body)
        if body_match is not None:
            button = partial(press, *map(int, body_match.groups()))
            return button
    raise ValueError(f"unrecognized button: {line!r}")


def parse_input(text: str) -> list[Button]:
    """Split puzzle input into buttons.

    Buttons are `[...]` tokens separated by whitespace; any number may share a
    line (the puzzle example puts them all on one space-separated line).
    """
    tokens = BUTTON_TOKEN.findall(text)
    buttons = [parse_button(token) for token in tokens]
    return buttons


def _explore(buttons: list[Button], max_presses: int | None) -> set[int]:
    """Every value reachable from START_VALUE, searching breadth-first.

    Each round presses every button on the values first reached in the previous
    round, so a value is expanded once. Stops after `max_presses` rounds, or when
    no new value appears if `max_presses` is None (finite only when the buttons
    keep values on a bounded screen).
    """
    reached = {START_VALUE}
    frontier = {START_VALUE}
    presses_made = 0
    while frontier and (max_presses is None or presses_made < max_presses):
        pressed = {button(value) for value in frontier for button in buttons}
        frontier = pressed - reached
        reached |= frontier
        presses_made += 1
    return reached


def reachable_numbers(buttons: list[Button], max_presses: int = MAX_PRESSES) -> set[int]:
    """Every integer reachable from 0 in at most `max_presses` button presses."""
    reachable = _explore(buttons, max_presses)
    return reachable


def part1(buttons: list[Button]) -> int:
    """Sum of every distinct number reachable in at most three presses."""
    reachable = reachable_numbers(buttons, max_presses=MAX_PRESSES)
    total = sum(reachable)
    return total


def cap_button(button: Button, max_digits: int = MAX_DIGITS) -> Button:
    """Wrap `button` so a result exceeding `max_digits` digits does nothing.

    The fancy microwave only displays at most `max_digits` digits; a press that
    would exceed that is a no-op, leaving the value unchanged.
    """
    screen_limit = 10**max_digits

    def capped_button(value: int) -> int:
        pressed = button(value)
        capped = value if pressed >= screen_limit else pressed
        return capped

    return capped_button


def reachable_numbers_any_presses(buttons: list[Button], max_digits: int = MAX_DIGITS) -> set[int]:
    """Every integer reachable in any number of presses on a `max_digits`-digit screen.

    With the digit cap and no-op edges the state space is finite (0..10**max_digits
    - 1), so unbounded-press reachability is a finite reachability query.
    """
    capped_buttons = [cap_button(button, max_digits) for button in buttons]
    reachable = _explore(capped_buttons, max_presses=None)
    return reachable


def part2(buttons: list[Button]) -> int:
    """Sum of every distinct number reachable in any number of presses.

    Part 2 keeps Part 1's button semantics but drops the three-press limit and
    adds a four-digit screen with a no-op safety cap.
    """
    reachable = reachable_numbers_any_presses(buttons, max_digits=MAX_DIGITS)
    total = sum(reachable)
    return total


def _report(
    label: str, solve_part: Callable[[list[Button]], int], buttons: list[Button]
) -> None:
    """Run one part, print its answer as `label=answer`, then its runtime."""
    start = time.perf_counter()
    answer = solve_part(buttons)
    elapsed = time.perf_counter() - start
    print(f"{label}={answer}")
    print(f"runtime: {elapsed:.6f}s")


def main() -> None:
    text = INPUT_PATH.read_text()
    buttons = parse_input(text)
    _report("part1", part1, buttons)
    _report("part2", part2, buttons)


if __name__ == "__main__":
    main()
