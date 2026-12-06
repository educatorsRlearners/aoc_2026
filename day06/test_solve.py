"""Tests for day06, built from the example in puzzle.md (no puzzle text copied here)."""

from __future__ import annotations

import re
from pathlib import Path

import networkx as nx
import pytest

from solve import (
    D4_TRANSFORMS,
    PART2_REAL_TARGETS,
    _apply_transform,
    _manhattan,
    _translate,
    fit_isometry,
    middle_light,
    parse_manual,
    part1,
    part2,
    reconstruct_lattice,
    verify_lattice,
)

PUZZLE_MD = Path(__file__).with_name("puzzle.md")
INPUT_TXT = PUZZLE_MD.with_name("input.txt")

MANUAL_MARKER = "following instruction manual:"
MANUAL_END_MARKER = "Visually"
MANUAL_LINE = re.compile(r"^\s*\d+-")


def _example_manual(puzzle_text: str) -> str:
    start = puzzle_text.find(MANUAL_MARKER)
    if start == -1:
        raise AssertionError("example manual marker not found in puzzle.md")

    end = puzzle_text.find(MANUAL_END_MARKER, start)
    block = puzzle_text[start:] if end == -1 else puzzle_text[start:end]
    lines = [line.strip() for line in block.splitlines() if MANUAL_LINE.match(line)]
    manual = "\n".join(lines)
    return manual


@pytest.fixture
def puzzle_text() -> str:
    text = PUZZLE_MD.read_text()
    return text


def _example_graph(puzzle_text: str) -> nx.Graph:
    graph = parse_manual(_example_manual(puzzle_text))
    return graph


def test_part1_example_middle_is_6(puzzle_text: str) -> None:
    graph = _example_graph(puzzle_text)
    assert part1(graph) == 6


def test_example_recovers_3x3_grid(puzzle_text: str) -> None:
    graph = _example_graph(puzzle_text)
    assert sorted(graph.nodes()) == list(range(1, 10))
    assert graph.number_of_nodes() == 9
    assert graph.number_of_edges() == 12


def test_example_center_matches_eccentricity_argmin(puzzle_text: str) -> None:
    graph = _example_graph(puzzle_text)
    eccentricities = nx.eccentricity(graph)
    assert middle_light(graph) == min(eccentricities, key=eccentricities.get)
    assert eccentricities[middle_light(graph)] == min(eccentricities.values())


def test_example_center_not_just_degree(puzzle_text: str) -> None:
    graph = _example_graph(puzzle_text)
    assert middle_light(graph) == 6


def test_connections_are_undirectional() -> None:
    graph = parse_manual("1-2\n")
    assert graph.has_edge(1, 2)
    assert graph.has_edge(2, 1)


def test_line_lists_multiple_neighbours() -> None:
    graph = parse_manual("5-7,6,2\n")
    assert graph.has_edge(5, 7)
    assert graph.has_edge(5, 6)
    assert graph.has_edge(5, 2)
    assert not graph.has_edge(7, 6)
    assert not graph.has_edge(7, 2)
    assert not graph.has_edge(6, 2)


def test_undirected_duplicate_listings_dedupe() -> None:
    graph = parse_manual("1-2\n2-1\n1-2\n")
    assert graph.number_of_edges() == 1


def test_duplicate_neighbour_in_list_dedupes() -> None:
    graph = parse_manual("1-2,2,2\n")
    assert graph.number_of_edges() == 1


def test_blank_lines_skipped() -> None:
    graph = parse_manual("1-2\n\n   \n2-1\n")
    assert sorted(graph.nodes()) == [1, 2]
    assert graph.number_of_edges() == 1


def test_whitespace_trimmed() -> None:
    graph = parse_manual("  1 - 2 , 3 \n")
    assert graph.has_edge(1, 2)
    assert graph.has_edge(1, 3)


def test_multidigit_ids() -> None:
    graph = parse_manual("100-204,305\n")
    assert graph.has_edge(100, 204)
    assert graph.has_edge(100, 305)


def test_light_with_no_listed_neighbours_is_node() -> None:
    graph = parse_manual("1-2\n5-\n")
    assert 5 in graph.nodes()
    assert graph.degree(5) == 0


def test_referenced_light_added_as_node() -> None:
    graph = parse_manual("1-2\n")
    assert 2 in graph.nodes()


def _grid(n: int, ids: list[int]) -> tuple[nx.Graph, dict[tuple[int, int], int]]:
    graph = nx.Graph()
    cells = {(r, c): ids[r * n + c] for r in range(n) for c in range(n)}
    graph.add_nodes_from(cells.values())
    for (r, c), node in cells.items():
        if r + 1 < n:
            graph.add_edge(node, cells[(r + 1, c)])
        if c + 1 < n:
            graph.add_edge(node, cells[(r, c + 1)])
    result = (graph, cells)
    return result


def test_3x3_permuted_ids_center() -> None:
    order = [10, 3, 99, 7, 42, 8, 5, 77, 1]
    graph, cells = _grid(3, order)
    assert middle_light(graph) == cells[(1, 1)] == 42


def test_5x5_grid_center() -> None:
    order = list(range(100, 125))
    graph, cells = _grid(5, order)
    assert middle_light(graph) == cells[(2, 2)]


def test_center_uses_shortest_paths_not_degree() -> None:
    order = list(range(1, 26))
    graph, cells = _grid(5, order)
    degree4 = {node for node, degree in graph.degree() if degree == 4}
    assert len(degree4) > 1
    assert middle_light(graph) == cells[(2, 2)]


def test_part2_example_id7_at_12_22(puzzle_text: str) -> None:
    graph = _example_graph(puzzle_text)
    answer = part2(
        graph,
        targets=((11, 20), (10, 22), (12, 20)),
        target_light_id=7,
        anchor_light_ids=(1, 2, 3),
    )
    assert answer == (12, 22)


def test_reconstruct_example_lattice_verifies(puzzle_text: str) -> None:
    graph = _example_graph(puzzle_text)
    positions = reconstruct_lattice(graph)
    assert len(positions) == graph.number_of_nodes()
    verify_lattice(graph, positions)
    assert len(set(positions.values())) == len(positions)


def test_reconstruct_example_is_3x3_unit_grid(puzzle_text: str) -> None:
    graph = _example_graph(puzzle_text)
    positions = reconstruct_lattice(graph)
    xs = {x for x, _ in positions.values()}
    ys = {y for _, y in positions.values()}
    assert len(xs) == 3 and len(ys) == 3
    for u, v in graph.edges():
        assert _manhattan(positions[u], positions[v]) == 1


def test_fit_isometry_identity() -> None:
    source = [(0, 0), (1, 0), (0, 1)]
    target = [(0, 0), (1, 0), (0, 1)]
    transform, offset = fit_isometry(source, target)
    assert transform == (1, 0, 0, 1)
    assert offset == (0, 0)


def test_fit_isometry_translation() -> None:
    source = [(0, 0), (1, 0), (0, 1)]
    target = [(5, 7), (6, 7), (5, 8)]
    transform, offset = fit_isometry(source, target)
    assert transform == (1, 0, 0, 1)
    assert offset == (5, 7)
    assert _translate(transform, offset, (0, 0)) == (5, 7)


def test_fit_isometry_rotation() -> None:
    source = [(0, 0), (1, 0), (0, 1)]
    target = [(0, 0), (0, 1), (-1, 0)]
    transform, _offset = fit_isometry(source, target)
    assert transform == (0, -1, 1, 0)


def test_fit_isometry_includes_reflection() -> None:
    source = [(0, 0), (1, 0), (0, 1)]
    target = [(0, 0), (-1, 0), (0, 1)]
    transform, _offset = fit_isometry(source, target)
    assert transform == (-1, 0, 0, 1)


def test_d4_has_eight_members_det_pm1() -> None:
    assert len(D4_TRANSFORMS) == 8
    for a, b, c, d in D4_TRANSFORMS:
        assert abs(a * d - b * c) == 1


def test_fit_isometry_applies_to_unknown_point() -> None:
    source = [(0, 0), (2, 0), (0, 2)]
    reflection = (0, 1, 1, 0)
    offset = (10, 20)
    target = [_translate(reflection, offset, p) for p in source]
    transform, got_offset = fit_isometry(source, target)
    probe = (1, 1)
    assert _translate(transform, got_offset, probe) == _translate(reflection, offset, probe)


def test_fit_isometry_rejects_noncongruent() -> None:
    source = [(0, 0), (1, 0), (0, 1)]
    target = [(0, 0), (2, 0), (0, 2)]
    with pytest.raises(ValueError):
        fit_isometry(source, target)


def test_fit_isometry_rejects_collinear_anchors() -> None:
    source = [(0, 0), (1, 0), (2, 0)]
    target = [(0, 0), (1, 0), (2, 0)]
    with pytest.raises(ValueError):
        fit_isometry(source, target)


def test_part2_real_targets_constant() -> None:
    assert PART2_REAL_TARGETS == ((47, 30), (29, 59), (56, 35))


def test_part2_real_input_reconstruction_verifies() -> None:
    graph = parse_manual(INPUT_TXT.read_text())
    positions = reconstruct_lattice(graph)
    verify_lattice(graph, positions)
    assert 2026 in positions


def test_apply_transform_d4() -> None:
    assert _apply_transform((0, -1, 1, 0), (1, 0)) == (0, 1)
    assert _apply_transform((-1, 0, 0, 1), (1, 0)) == (-1, 0)
