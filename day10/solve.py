"""Day 10: Icy Expanse.

Each region is a maze, modelled as a graph: every path, robot and shelter tile
is a node, joined to its up/down/left/right neighbours.

Robots are interchangeable, so collisions never cost extra instructions: if one
robot would step onto another, the other one can carry on along the same route
instead. The fewest instructions is therefore the cheapest way to pair each
robot with its own shelter, where a pairing costs the robot's shortest path
length to that shelter. scipy's linear_sum_assignment finds that pairing.

Part 2 (broadcast mode) sends every instruction to every robot at once. Each
robot is walled into its own compartment with one shelter, so robots never
meet; the hard part is that they all move together. An A* search explores
where all the robots are at once, guided by the robot furthest from shelter.
"""

from __future__ import annotations

import heapq
import time
from collections.abc import Callable
from dataclasses import dataclass
from math import prod
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import linear_sum_assignment

INPUT_PATH = Path(__file__).with_name("input.txt")

CRYSTAL = "#"
ROBOT = "@"
SHELTER = "S"

# Instruction letters as used in the puzzle, with their (row, column) step.
DIRECTIONS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}

Position = tuple[int, int]
Robots = tuple[Position, ...]


@dataclass(frozen=True)
class Region:
    maze: nx.Graph
    robots: list[Position]
    shelters: list[Position]


def parse_region(text: str) -> Region:
    """Turn one region's map into a maze graph plus robot and shelter spots."""
    lines = text.splitlines()
    tiles = {
        (row, column): tile
        for row, line in enumerate(lines)
        for column, tile in enumerate(line)
        if tile != CRYSTAL
    }
    # A full grid with up/down/left/right links, cut down to the walkable tiles.
    grid = nx.grid_2d_graph(len(lines), max(len(line) for line in lines))
    maze = nx.Graph(grid.subgraph(tiles))
    robots = [position for position, tile in tiles.items() if tile == ROBOT]
    shelters = [position for position, tile in tiles.items() if tile == SHELTER]
    region = Region(maze, robots, shelters)
    return region


def parse(text: str) -> list[Region]:
    """Regions are separated by blank lines."""
    regions = [parse_region(block) for block in text.strip().split("\n\n")]
    return regions


def instructions_to_shelters(region: Region, robot: Position) -> list[float]:
    """Instructions for one robot to reach each shelter.

    A shelter the robot can't reach costs infinity, so it is never chosen.
    """
    distances = nx.single_source_shortest_path_length(region.maze, robot)
    instructions = [distances.get(shelter, np.inf) for shelter in region.shelters]
    return instructions


def cost_matrix(region: Region) -> np.ndarray:
    """Instructions for each robot (row) to reach each shelter (column)."""
    costs = np.array([instructions_to_shelters(region, robot) for robot in region.robots])
    return costs


def fewest_instructions(region: Region) -> int:
    """Fewest instructions to move every robot into its own shelter."""
    costs = cost_matrix(region)
    robot_rows, shelter_columns = linear_sum_assignment(costs)
    instructions = int(costs[robot_rows, shelter_columns].sum())
    return instructions


def part1(regions: list[Region]) -> int:
    """Product of every region's fewest instructions."""
    product = prod(fewest_instructions(region) for region in regions)
    return product


def move_robot(region: Region, robot: Position, direction: str) -> Position:
    """Step one tile in `direction`, unless a crystal is in the way."""
    row, column = robot
    row_step, column_step = DIRECTIONS[direction]
    target = (row + row_step, column + column_step)
    new_position = target if target in region.maze else robot
    return new_position


def broadcast(region: Region, robots: Robots, direction: str) -> Robots:
    """Send one instruction to every robot in the region."""
    moved = tuple(move_robot(region, robot, direction) for robot in robots)
    return moved


def move_table(region: Region, direction: str) -> dict[Position, Position]:
    """Where a robot on each tile ends up after one `direction` instruction.

    Worked out once per region, so the search looks moves up instead of
    recomputing them millions of times.
    """
    table = {tile: move_robot(region, tile, direction) for tile in region.maze}
    return table


class BroadcastSearch:
    """A* search for the fewest broadcasts that shelter every robot at once.

    A state is where all the robots are. Each instruction moves a robot at
    most one step, so the robot furthest from its shelter needs at least that
    many more instructions. That guess never overestimates, so the first
    all-sheltered state taken off the frontier used the fewest instructions.
    """

    def __init__(self, region: Region) -> None:
        self.region = region
        self.moves = [move_table(region, direction) for direction in DIRECTIONS]
        # One shelter per compartment, so the nearest shelter is the robot's own.
        self.steps_to_shelter = nx.multi_source_dijkstra_path_length(
            region.maze, set(region.shelters)
        )
        self.fewest_sent: dict[Robots, int] = {}
        self.frontier: list[tuple[int, int, Robots]] = []

    def fewest_instructions_left(self, robots: Robots) -> int:
        """A lower bound: the furthest robot still has to walk home."""
        furthest = int(max(self.steps_to_shelter[robot] for robot in robots))
        return furthest

    def all_sheltered(self, robots: Robots) -> bool:
        sheltered = self.fewest_instructions_left(robots) == 0
        return sheltered

    def reached_sooner(self, robots: Robots, sent: int) -> bool:
        """Have these positions already been reached in `sent` or fewer?"""
        sooner = robots in self.fewest_sent and self.fewest_sent[robots] <= sent
        return sooner

    def queue(self, robots: Robots, sent: int) -> None:
        """Add `robots` to the frontier, unless they were reached sooner already."""
        if self.reached_sooner(robots, sent):
            return
        self.fewest_sent[robots] = sent
        estimate = sent + self.fewest_instructions_left(robots)
        heapq.heappush(self.frontier, (estimate, sent, robots))

    def queue_every_broadcast(self, robots: Robots, sent: int) -> None:
        for move in self.moves:
            moved = tuple(move[robot] for robot in robots)
            self.queue(moved, sent + 1)

    def search(self) -> int:
        """Fewest instructions sent before every robot is sheltered."""
        self.queue(tuple(self.region.robots), 0)
        while self.frontier:
            _, sent, robots = heapq.heappop(self.frontier)
            if sent > self.fewest_sent[robots]:
                continue  # Stale entry: a quicker route was queued after this one.
            if self.all_sheltered(robots):
                return sent
            self.queue_every_broadcast(robots, sent)
        raise ValueError("The robots can never all be sheltered at once")


def fewest_broadcasts(region: Region) -> int:
    """Fewest broadcast instructions that put every robot in a shelter at once."""
    instructions = BroadcastSearch(region).search()
    return instructions


def part2(regions: list[Region]) -> int:
    """Product of every region's fewest broadcast instructions."""
    product = prod(fewest_broadcasts(region) for region in regions)
    return product


def print_timed(label: str, part: Callable[[list[Region]], int], regions: list[Region]) -> None:
    """Run one part and print its answer with how long it took."""
    start = time.perf_counter()
    answer = part(regions)
    elapsed = time.perf_counter() - start
    print(f"{label}: {answer} ({elapsed:.3f}s)")


def main() -> None:
    regions = parse(INPUT_PATH.read_text())
    print_timed("Part 1", part1, regions)
    print_timed("Part 2", part2, regions)


if __name__ == "__main__":
    main()
