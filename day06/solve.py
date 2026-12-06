"""Day 6 solver."""

from __future__ import annotations

from math import isqrt
from pathlib import Path

import networkx as nx

INPUT_PATH = Path(__file__).with_name("input.txt")

NEIGHBOUR_SEPARATOR = "-"
NEIGHBOUR_LIST_SEPARATOR = ","

Point = tuple[int, int]
Transform = tuple[int, int, int, int]

TARGET_LIGHT_ID = 2026
ANCHOR_LIGHT_IDS = (1, 2, 3)
PART2_REAL_TARGETS = ((47, 30), (29, 59), (56, 35))

ORTHOGONAL_STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))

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
    """Build an undirected graph from the instruction manual."""
    graph = nx.Graph()
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        _add_manual_line(graph, stripped)
    return graph


def _add_manual_line(graph: nx.Graph, line: str) -> None:
    left, separator, rest = line.partition(NEIGHBOUR_SEPARATOR)
    if not separator:
        raise ValueError(f"unrecognized manual line: {line!r}")

    light = int(left.strip())
    graph.add_node(light)

    for token in rest.split(NEIGHBOUR_LIST_SEPARATOR):
        token = token.strip()
        if not token:
            continue
        neighbour = int(token)
        graph.add_edge(light, neighbour)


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


def _manhattan(p: Point, q: Point) -> int:
    distance = abs(p[0] - q[0]) + abs(p[1] - q[1])
    return distance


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

    corner_a = corners[0]
    from_a = nx.single_source_shortest_path_length(graph, corner_a)
    corner_b = next(corner for corner in corners if from_a[corner] == side - 1)
    from_b = nx.single_source_shortest_path_length(graph, corner_b)

    positions: dict[int, Point] = {}
    for light in graph:
        y = (from_a[light] + from_b[light] - (side - 1)) // 2
        x = from_a[light] - y
        positions[light] = (x, y)
    return positions


def verify_lattice(graph: nx.Graph, positions: dict[int, Point]) -> None:
    """Assert `positions` is an exact unit square-lattice embedding of `graph`."""
    coordinates = list(positions.values())
    if len(set(coordinates)) != len(coordinates):
        raise ValueError("embedding is not injective")

    at: dict[Point, int] = {point: light for light, point in positions.items()}
    for light, point in positions.items():
        for dx, dy in ORTHOGONAL_STEPS:
            neighbour_point = (point[0] + dx, point[1] + dy)
            neighbour = at.get(neighbour_point)
            if neighbour is not None and not graph.has_edge(light, neighbour):
                raise ValueError("unit-adjacent lights lack a wire")

    for u, v in graph.edges():
        if _manhattan(positions[u], positions[v]) != 1:
            raise ValueError("wired lights are not unit distance apart")


def fit_isometry(source: list[Point], target: list[Point]) -> tuple[Transform, Point]:
    """Unique D4 + translation mapping source triangle onto target triangle."""
    p1, p2, p3 = source
    t1, t2, t3 = target

    s2 = (p2[0] - p1[0], p2[1] - p1[1])
    s3 = (p3[0] - p1[0], p3[1] - p1[1])
    v2 = (t2[0] - t1[0], t2[1] - t1[1])
    v3 = (t3[0] - t1[0], t3[1] - t1[1])

    matches: list[tuple[Transform, Point]] = []
    for transform in D4_TRANSFORMS:
        if _apply_transform(transform, s2) != v2:
            continue
        if _apply_transform(transform, s3) != v3:
            continue
        rotated_p1 = _apply_transform(transform, p1)
        offset = (t1[0] - rotated_p1[0], t1[1] - rotated_p1[1])
        matches.append((transform, offset))

    if len(matches) != 1:
        raise ValueError(f"expected a unique orientation, got {len(matches)}")

    transform, offset = matches[0]
    answer = (transform, offset)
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
