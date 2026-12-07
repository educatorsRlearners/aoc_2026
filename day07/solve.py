"""Day 7 solver."""

from __future__ import annotations

import re
import time
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Callable, cast

import z3

INPUT_PATH = Path(__file__).with_name("input.txt")

AT = re.compile(r"(?P<name>[A-Z]+) is at (?P<x>-?\d+),(?P<y>-?\d+)")
OFFSET = re.compile(r"(?P<name>[A-Z]+) is (?P<dx>[+-]\d+),(?P<dy>[+-]\d+) from (?P<origin>[A-Z]+)")
BETWEEN = re.compile(r"(?P<name>[A-Z]+) is between (?P<first>[A-Z]+) and (?P<second>[A-Z]+)")

Point = tuple[Fraction, Fraction]
Coordinates = tuple[z3.ArithRef, z3.ArithRef]
CoordinatesOf = Callable[[str], Coordinates]
# z3's stubs type `a == b` as `BoolRef | bool`, so equations are annotated the same way.
Equation = z3.BoolRef | bool

SHOVEL_NAME = "SHOVEL"
BARREL_NAME = "X"


@dataclass(frozen=True)
class Absolute:
    """`X is at x,y`"""

    name: str
    x: int
    y: int

    def equations(self, coordinates_of: CoordinatesOf) -> list[Equation]:
        x, y = coordinates_of(self.name)
        equations = [x == self.x, y == self.y]
        return equations


@dataclass(frozen=True)
class Offset:
    """`Y is dx,dy from X`"""

    name: str
    dx: int
    dy: int
    origin: str

    def equations(self, coordinates_of: CoordinatesOf) -> list[Equation]:
        x, y = coordinates_of(self.name)
        origin_x, origin_y = coordinates_of(self.origin)
        equations = [x == origin_x + self.dx, y == origin_y + self.dy]
        return equations


@dataclass(frozen=True)
class Midpoint:
    """`Z is between X and Y`"""

    name: str
    first: str
    second: str

    def equations(self, coordinates_of: CoordinatesOf) -> list[Equation]:
        x, y = coordinates_of(self.name)
        first_x, first_y = coordinates_of(self.first)
        second_x, second_y = coordinates_of(self.second)
        equations = [2 * x == first_x + second_x, 2 * y == first_y + second_y]
        return equations


Instruction = Absolute | Offset | Midpoint


def parse_instructions(text: str) -> list[Instruction]:
    """Read every line. A name may appear on several lines; each line is a separate fact."""
    instructions: list[Instruction] = []
    for line in text.splitlines():
        if match := AT.fullmatch(line):
            instructions.append(Absolute(match["name"], int(match["x"]), int(match["y"])))
        elif match := OFFSET.fullmatch(line):
            instructions.append(Offset(match["name"], int(match["dx"]), int(match["dy"]), match["origin"]))
        elif match := BETWEEN.fullmatch(line):
            instructions.append(Midpoint(match["name"], match["first"], match["second"]))
    return instructions


def locate(instructions: list[Instruction], name: str) -> Point:
    """Find `name` from all the instructions at once.

    Each instruction is an equation, and it works in both directions: an offset also places
    its origin, and a midpoint plus one end places the other end. So the instructions are
    solved together as a linear system instead of followed from `name` outwards.
    """
    variables: dict[str, Coordinates] = {}

    def coordinates_of(location: str) -> Coordinates:
        if location not in variables:
            variables[location] = (z3.Real(f"{location}.x"), z3.Real(f"{location}.y"))
        return variables[location]

    solver = z3.Solver()
    for instruction in instructions:
        solver.add(instruction.equations(coordinates_of))
    if solver.check() != z3.sat:
        raise ValueError("The instructions contradict each other")

    axes = coordinates_of(name)
    located = read_point(solver.model(), axes)
    if has_another_solution(solver, axes, located):
        raise ValueError(f"The instructions do not pin down {name}")
    return located


def read_point(model: z3.ModelRef, axes: Coordinates) -> Point:
    x, y = (cast(z3.RatNumRef, model.eval(axis, model_completion=True)).as_fraction() for axis in axes)
    point = (x, y)
    return point


def has_another_solution(solver: z3.Solver, axes: Coordinates, point: Point) -> bool:
    """True when the instructions allow `axes` to differ from `point`."""
    differs = z3.Or([axis != value for axis, value in zip(axes, point)])
    result = solver.check(differs)
    another_solution_exists = result != z3.unsat
    return another_solution_exists


def format_point(point: Point) -> str:
    """Write a point as `x,y`, using whole numbers when possible."""
    x, y = (str(c.numerator) if c.denominator == 1 else str(float(c)) for c in point)
    formatted = f"{x},{y}"
    return formatted


def part1(instructions: list[Instruction]) -> str:
    """Coordinates of the SHOVEL."""
    shovel = locate(instructions, SHOVEL_NAME)
    answer = format_point(shovel)
    return answer


def part2(instructions: list[Instruction]) -> str:
    """Coordinates of the X, where the barrel of quantum uncertainty is buried."""
    barrel = locate(instructions, BARREL_NAME)
    answer = format_point(barrel)
    return answer


def main() -> None:
    instructions = parse_instructions(INPUT_PATH.read_text())

    start = time.perf_counter()
    answer = part1(instructions)
    elapsed = time.perf_counter() - start
    print(f"Part 1: {answer} ({elapsed:.4f}s)")

    start = time.perf_counter()
    answer = part2(instructions)
    elapsed = time.perf_counter() - start
    print(f"Part 2: {answer} ({elapsed:.4f}s)")


if __name__ == "__main__":
    main()
