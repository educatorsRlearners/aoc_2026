"""Day 11: Sprawling Warehouse.

Part 1 is a single pass through the program: every instruction runs at most
once, top to bottom, and its condition tests the accumulator value from just
before that instruction. There is nothing to search for, so plain simulation
is enough.

Part 2 turns the program around: it asks which starting values end at 2026.
Each instruction is a bijection when it runs, and does nothing when its guard
fails, so every instruction has two bounded preimage pieces. Tracking those
pieces as merged integer intervals counts every answer exactly, without
enumerating the hundreds of trillions of location IDs.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass
from pathlib import Path

INPUT_PATH = Path(__file__).with_name("input.txt")

ITEM_NUMBER = 2026

ADD = "add"
SUBTRACT_FROM_CONSTANT = "subtract_from_constant"

Interval = tuple[int, int]

INSTRUCTION_LINE = re.compile(
    r"^acc = (?:(?:acc \+ (?P<add>[+-]?\d+))"
    r"|(?:(?P<base>[+-]?\d+) - acc))"
    r"(?: if acc (?P<comparison>[<>]) (?P<threshold>[+-]?\d+))?$"
)


@dataclass(frozen=True)
class Instruction:
    """One accumulator operation, optionally guarded by a condition."""

    operation: str
    operand: int
    comparison: str | None = None
    threshold: int = 0

    def applies(self, accumulator: int) -> bool:
        """Whether the guard is satisfied by the current accumulator value."""
        if self.comparison is None:
            return True
        if self.comparison == "<":
            is_below = accumulator < self.threshold
            return is_below
        is_above = accumulator > self.threshold
        return is_above

    def apply(self, accumulator: int) -> int:
        """Run the instruction, ignoring its guard."""
        if self.operation == ADD:
            result = accumulator + self.operand
        else:
            result = self.operand - accumulator
        return result


def parse_instruction(line: str) -> Instruction:
    """Parse one line such as `acc = 1538 - acc if acc > 1055`."""
    match = INSTRUCTION_LINE.fullmatch(line)
    if match is None:
        raise ValueError(f"Unrecognised instruction: {line!r}")

    comparison = match["comparison"]
    threshold = int(match["threshold"]) if match["threshold"] is not None else 0

    if match["add"] is not None:
        instruction = Instruction(
            operation=ADD,
            operand=int(match["add"]),
            comparison=comparison,
            threshold=threshold,
        )
    else:
        instruction = Instruction(
            operation=SUBTRACT_FROM_CONSTANT,
            operand=int(match["base"]),
            comparison=comparison,
            threshold=threshold,
        )
    return instruction


def parse(text: str) -> list[Instruction]:
    """Parse the whole program, one instruction per non-empty line."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    instructions = [parse_instruction(line) for line in lines]
    return instructions


def run(instructions: list[Instruction], start: int) -> int:
    """Execute the program once, returning the final accumulator value."""
    accumulator = start
    for instruction in instructions:
        if instruction.applies(accumulator):
            accumulator = instruction.apply(accumulator)
    return accumulator


def part1(instructions: list[Instruction]) -> int:
    """Location ID reported for the item number."""
    location = run(instructions, ITEM_NUMBER)
    return location


def clip(interval: Interval, lower: int | None, upper: int | None) -> Interval | None:
    """Intersect an interval with optional lower and upper bounds."""
    lo, hi = interval
    if lower is not None:
        lo = max(lo, lower)
    if upper is not None:
        hi = min(hi, upper)
    if lo <= hi:
        clipped = (lo, hi)
    else:
        clipped = None
    return clipped


def inverse_interval(interval: Interval, instruction: Instruction) -> Interval:
    """Inputs that the instruction sends into interval when it runs."""
    lo, hi = interval
    if instruction.operation == ADD:
        inverse = (lo - instruction.operand, hi - instruction.operand)
    else:
        # acc = X - acc is its own inverse, with the endpoints swapped.
        inverse = (instruction.operand - hi, instruction.operand - lo)
    return inverse


def guard_bounds(
    instruction: Instruction, *, holds: bool
) -> tuple[int | None, int | None]:
    """Inclusive bounds where the guard does (or does not) hold."""
    if instruction.comparison == "<":
        bounds = (
            (None, instruction.threshold - 1)
            if holds
            else (instruction.threshold, None)
        )
    else:
        bounds = (
            (instruction.threshold + 1, None)
            if holds
            else (None, instruction.threshold)
        )
    return bounds


def split_preimages(interval: Interval, instruction: Instruction) -> list[Interval]:
    """Inputs that end up in interval after this instruction.

    The instruction either runs, so the input comes from the inverse interval
    and satisfies the guard, or it is skipped, so the input is already in
    interval and fails the guard.
    """
    candidates: list[Interval] = []

    inverse = inverse_interval(interval, instruction)
    if instruction.comparison is None:
        candidates.append(inverse)
    else:
        lower, upper = guard_bounds(instruction, holds=True)
        runs = clip(inverse, lower, upper)
        if runs is not None:
            candidates.append(runs)

        lower, upper = guard_bounds(instruction, holds=False)
        skipped = clip(interval, lower, upper)
        if skipped is not None:
            candidates.append(skipped)

    return candidates


def merge_intervals(intervals: list[Interval]) -> list[Interval]:
    """Sort intervals and join any that touch or overlap."""
    if not intervals:
        return []

    ordered = sorted(intervals)
    merged = [list(ordered[0])]
    for lo, hi in ordered[1:]:
        last = merged[-1]
        if lo <= last[1] + 1:
            last[1] = max(last[1], hi)
        else:
            merged.append([lo, hi])
    result = [(lo, hi) for lo, hi in merged]
    return result


def preimages(instructions: list[Instruction], target: int) -> list[Interval]:
    """Every starting accumulator whose final value is target."""
    values: list[Interval] = [(target, target)]
    for instruction in reversed(instructions):
        candidates: list[Interval] = []
        for interval in values:
            candidates.extend(split_preimages(interval, instruction))
        values = merge_intervals(candidates)
    return values


def count_values(intervals: list[Interval]) -> int:
    """How many integers the intervals contain."""
    total = sum(hi - lo + 1 for lo, hi in intervals)
    return total


def part2(instructions: list[Instruction]) -> int:
    """How many location IDs produce the item number."""
    intervals = preimages(instructions, ITEM_NUMBER)
    count = count_values(intervals)
    return count


def main() -> None:
    instructions = parse(INPUT_PATH.read_text())
    for label, solve in (("Part 1", part1), ("Part 2", part2)):
        start = time.perf_counter()
        answer = solve(instructions)
        elapsed = time.perf_counter() - start
        print(f"{label}: {answer} ({elapsed:.3f}s)")


if __name__ == "__main__":
    main()
