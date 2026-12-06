"""Day 6 solver."""

from __future__ import annotations

import re
from math import isqrt
from pathlib import Path

import networkx as nx
import numpy as np

INPUT_PATH = Path(__file__).with_name("input.txt")

LIGHT_ID = re.compile(r"\d+")

Point = tuple[int, int]
Transform = tuple[int, int, int, int]

TARGET_LIGHT_ID = 2026
ANCHOR_LIGHT_IDS = (1, 2, 3)
PART2_REAL_TARGETS = ((47, 30), (29, 59), (56, 35))

# The dihedral group D4: integer orthogonal matrices [[a, b], [c, d]], det +-1.
D4_TRANSFORMS = (
    (1, 0, 0, 1),  # identity
    (0, -1, 1, 0),  # rotate 90
    (-1, 0, 0, -1),  # rotate 180
    (0, 1, -1, 0),  # rotate 270
    (-1, 0, 0, 1),  # reflect across y-axis (x -> -x)
    (1, 0, 0, -1),  # reflect across x-axis (y -> -y)
    (0, 1, 1, 0),  # reflect across y = x (transpose)
    (0, -1, -1, 0),  # reflect across y = -x
)


def parse_manual(text: str) -> nx.Graph:
    """Build an undirected graph from the instruction manual.

    Each non-blank line is a light ID followed by the IDs it is wired to.
    """
    id_rows = [[int(light) for light in LIGHT_ID.findall(line)] for line in text.splitlines()]
    rows = [row for row in id_rows if row]

    graph = nx.Graph()
    graph.add_nodes_from(light for light, *_ in rows)
    graph.add_edges_from((light, neighbour) for light, *neighbours in rows for neighbour in neighbours)
    return graph


def middle_light(graph: nx.Graph) -> int:
    """ID of the light exactly in the middle of the square grid.

    Once the lights are laid out on the lattice, the middle is the centre cell.
    Only an odd side length has a single centre cell, so an even one has no
    unique middle. Orientation can't matter: the centre is fixed by every
    rotation and reflection.
    """
    positions = reconstruct_lattice(graph)
    side = isqrt(len(positions))
    if side % 2 == 0:
        raise ValueError(f"a {side} x {side} grid has no unique middle light")

    light_at = {point: light for light, point in positions.items()}
    centre = (side // 2, side // 2)
    answer = light_at[centre]
    return answer


def part1(graph: nx.Graph) -> int:
    """ID of the light in the middle of the grid."""
    answer = middle_light(graph)
    return answer


def _apply_transform(transform: Transform, point: Point) -> Point:
    a, b, c, d = transform
    x, y = point
    image = (a * x + b * y, c * x + d * y)
    return image


def _translate(transform: Transform, offset: Point, point: Point) -> Point:
    rotated = _apply_transform(transform, point)
    image = (rotated[0] + offset[0], rotated[1] + offset[1])
    return image


def reconstruct_lattice(graph: nx.Graph) -> dict[int, Point]:
    """Recover integer (x, y) coordinates for every light.

    The wiring is a full `side` x `side` square lattice with arbitrary IDs, so
    coordinates follow from distances to two adjacent corners. Put corner A at
    (0, 0) and the adjacent corner B at (side - 1, 0). A light at (x, y) is then
    x + y from A and (side - 1 - x) + y from B, which solves to
    y = (from_a + from_b - (side - 1)) / 2 and x = from_a - y.
    The result is correct up to rotation/reflection, which `fit_isometry` fixes.
    """
    side = isqrt(graph.number_of_nodes())
    if side * side != graph.number_of_nodes():
        raise ValueError("lights do not form a square grid")

    corners = sorted(light for light, degree in graph.degree() if degree == 2)
    if len(corners) != 4:
        raise ValueError(f"expected 4 corner lights, got {len(corners)}")

    from_a = nx.single_source_shortest_path_length(graph, corners[0])
    corner_b = next(corner for corner in corners if from_a[corner] == side - 1)
    from_b = nx.single_source_shortest_path_length(graph, corner_b)

    positions = {light: _lattice_point(from_a[light], from_b[light], side) for light in graph}
    return positions


def _lattice_point(from_a: int, from_b: int, side: int) -> Point:
    y = (from_a + from_b - (side - 1)) // 2
    point = (from_a - y, y)
    return point


def verify_lattice(graph: nx.Graph, positions: dict[int, Point]) -> None:
    """Raise unless `positions` is an exact unit square-lattice embedding of `graph`.

    Distinct points filling a `side` x `side` box, with every wire joining
    unit-distance points and as many wires as the full lattice has, leave no
    unit-adjacent pair without a wire.
    """
    points = np.array([positions[light] for light in graph])
    wired_pairs = np.array([(positions[u], positions[v]) for u, v in graph.edges])
    side = isqrt(len(points))

    wire_lengths = np.abs(wired_pairs[:, 0] - wired_pairs[:, 1]).sum(axis=1)
    checks = {
        "embedding is not injective": len(np.unique(points, axis=0)) == len(points),
        "embedding leaves the square grid": points.min() >= 0 and points.max() < side,
        "wired lights are not unit distance apart": bool((wire_lengths == 1).all()),
        "unit-adjacent lights lack a wire": graph.number_of_edges() == 2 * side * (side - 1),
    }
    failures = [message for message, holds in checks.items() if not holds]
    if failures:
        raise ValueError(failures[0])


def fit_isometry(source: list[Point], target: list[Point]) -> tuple[Transform, Point]:
    """Unique D4 + translation mapping source triangle onto target triangle."""
    source_points, target_points = np.array(source), np.array(target)
    source_legs = (source_points[1:] - source_points[0]).T  # columns: p2 - p1, p3 - p1
    target_legs = (target_points[1:] - target_points[0]).T

    transforms = np.array(D4_TRANSFORMS).reshape(-1, 2, 2)
    maps_legs = (transforms @ source_legs == target_legs).all(axis=(1, 2))
    matches = np.flatnonzero(maps_legs)
    if len(matches) != 1:
        raise ValueError(f"expected a unique orientation, got {len(matches)}")

    transform = transforms[matches[0]]
    offset = target_points[0] - transform @ source_points[0]
    a, b, c, d = map(int, transform.flat)
    offset_x, offset_y = map(int, offset)
    answer = ((a, b, c, d), (offset_x, offset_y))
    return answer


def part2(
    graph: nx.Graph,
    targets: tuple[Point, Point, Point] = PART2_REAL_TARGETS,
    target_light_id: int = TARGET_LIGHT_ID,
    anchor_light_ids: tuple[int, int, int] = ANCHOR_LIGHT_IDS,
) -> Point:
    """Coordinates of `target_light_id` once anchors land on `targets`.

    Part 1 only needs the lattice layout; Part 2 also restores orientation by
    flipping/rotating/translating so the anchor lights land on `targets`.
    """
    positions = reconstruct_lattice(graph)
    verify_lattice(graph, positions)

    a1, a2, a3 = anchor_light_ids
    source = [positions[a1], positions[a2], positions[a3]]
    transform, offset = fit_isometry(source, list(targets))

    answer = _translate(transform, offset, positions[target_light_id])
    return answer


def main() -> None:
    text = INPUT_PATH.read_text()
    graph = parse_manual(text)

    answer1 = part1(graph)
    answer2 = part2(graph)

    print(f"part1={answer1} part2={answer2[0]},{answer2[1]}")


if __name__ == "__main__":
    main()
