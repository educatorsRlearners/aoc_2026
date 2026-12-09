"""Day 9: Peaceful Parlor.

The big idea: it's a network (a graph). Every tile is a node, and a possible
wire between two neighbouring tiles is an edge joining their nodes. Each node
must end up with exactly two edges (its two "arms").

We start with every edge that *might* exist, then play detective:
- A node with only two possible edges left must use both of them.
- A node that already has two sure edges can drop all its other possible edges.
Keep going until nothing changes. A node with two sure edges has been figured
out, and the directions of those edges tell us its shape.

Part 2 needs every node figured out, with all the edges joining into ONE big
loop. We give each possible edge a switch (on = the edge is really there) and
let the z3 solver flip switches so every node has exactly two edges on. If the
answer is several small loops, we add the rule "each small loop needs an edge
leaving it" and ask again, until it is one loop.
"""

from __future__ import annotations

import time
from collections.abc import Iterable
from pathlib import Path

import networkx as nx
from z3 import Bool, BoolRef, Or, PbEq, Solver, is_true, sat

INPUT_PATH = Path(__file__).with_name("input.txt")

OBSTRUCTION = "#"
DAMAGED = "."
ARMS_PER_TRACE = 2

# Directions as (row change, column change).
UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)

# Which way each shape's two arms point.
ARMS = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT},
}
SHAPE_BY_ARMS = {frozenset(arms): shape for shape, arms in ARMS.items()}

BASE_PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

Position = tuple[int, int]
Direction = tuple[int, int]
Edge = tuple[Position, Position]
Switches = dict[frozenset[Position], BoolRef]


def parse(text: str) -> list[str]:
    """Cut the picture of the mainboard into rows, one string per row."""
    rows = text.split()
    return rows


def arms_allowed(tile: str) -> set[Direction]:
    """Which ways could this tile reach out? A smudge could reach any way."""
    if tile == DAMAGED:
        return {UP, DOWN, LEFT, RIGHT}
    return ARMS[tile]


def trace_tiles(board: list[str]) -> dict[Position, str]:
    """Every tile that isn't an obstruction, keyed by where it is.

    Looking a spot up here also answers "is there a board there at all?", so
    the edge of the board and obstructions both look like "nothing".
    """
    tiles = {
        (row, column): tile
        for row, line in enumerate(board)
        for column, tile in enumerate(line)
        if tile != OBSTRUCTION
    }
    return tiles


def possible_edges(board: list[str]) -> nx.Graph:
    """Build the graph of every edge that could exist between neighbouring nodes.

    An edge is only added if both tiles are happy to reach toward each other.
    """
    tiles = trace_tiles(board)
    graph = nx.Graph()
    graph.add_nodes_from(tiles)
    for (row, column), tile in tiles.items():
        for row_step, column_step in arms_allowed(tile):
            neighbour = (row + row_step, column + column_step)
            if neighbour not in tiles:
                continue
            reverse = (-row_step, -column_step)
            if reverse in arms_allowed(tiles[neighbour]):
                graph.add_edge((row, column), neighbour)
    return graph


def narrow_edges(board: list[str]) -> tuple[nx.Graph, nx.Graph]:
    """Cross off maybes until nothing changes.

    Returns (maybe, sure): the edges that could still exist, and the edges we
    are certain about. Every sure edge is also still in maybe.
    """
    maybe = possible_edges(board)
    sure = nx.Graph()
    sure.add_nodes_from(maybe)
    something_changed = True
    while something_changed:
        something_changed = False
        for node in maybe:
            if maybe.degree(node) == ARMS_PER_TRACE and sure.degree(node) < ARMS_PER_TRACE:
                sure.add_edges_from(maybe.edges(node))
                something_changed = True
            if sure.degree(node) == ARMS_PER_TRACE and maybe.degree(node) > ARMS_PER_TRACE:
                extra = [edge for edge in maybe.edges(node) if not sure.has_edge(*edge)]
                maybe.remove_edges_from(extra)
                something_changed = True
    return maybe, sure


def deduce(board: list[str]) -> nx.Graph:
    """Return the graph of edges we are sure about."""
    _, sure = narrow_edges(board)
    return sure


def shape_at(node: Position, sure: nx.Graph) -> str | None:
    """The shape of a node, if it has two sure edges; otherwise None."""
    if sure.degree(node) != ARMS_PER_TRACE:
        return None
    row, column = node
    arms = frozenset((r - row, c - column) for r, c in sure.neighbors(node))
    shape = SHAPE_BY_ARMS[arms]
    return shape


def redraw(board: list[str], sure: nx.Graph) -> list[str]:
    """Redraw the board, filling in every node that has two sure edges."""
    repaired = [
        "".join(
            shape_at((row, column), sure) or tile
            for column, tile in enumerate(line)
        )
        for row, line in enumerate(board)
    ]
    return repaired


def repaired_board(board: list[str]) -> list[str]:
    """Redraw the board, filling in every smudge we could figure out."""
    sure = deduce(board)
    repaired = redraw(board, sure)
    return repaired


def print_time(shape: str, row: int, column: int) -> int:
    """Microseconds to print one tile.

    Tiles further down and (much) further right are slower to print, so the
    base time is multiplied by a position factor.
    """
    position_factor = 1 + row + 1000 * column
    microseconds = BASE_PRINT_TIME[shape] * position_factor
    return microseconds


def total_print_time(repaired: list[str]) -> int:
    """Add up the print time of every tile that is a known trace."""
    times = [
        print_time(tile, row, column)
        for row, line in enumerate(repaired)
        for column, tile in enumerate(line)
        if tile in BASE_PRINT_TIME
    ]
    total = sum(times)
    return total


def part1(board: list[str]) -> int:
    """Add up the print time of every tile we know or worked out."""
    repaired = repaired_board(board)
    total = total_print_time(repaired)
    return total


def undecided_edges(maybe: nx.Graph, sure: nx.Graph) -> nx.Graph:
    """The edges we still don't know about: possible, but not yet sure.

    Only these need the solver; the sure edges are already settled.
    """
    undecided = nx.Graph()
    undecided.add_edges_from(edge for edge in maybe.edges if not sure.has_edge(*edge))
    return undecided


def edge_switches(undecided: nx.Graph) -> Switches:
    """Give every undecided edge a yes/no switch: is this edge really there?

    The edge is keyed by the pair of its nodes, so (a, b) and (b, a) share one.
    """
    switches = {
        frozenset(edge): Bool(f"edge_{edge[0]}_{edge[1]}") for edge in undecided.edges
    }
    return switches


def switches_of(edges: Iterable[Edge], switches: Switches) -> list[BoolRef]:
    """Look up the switch for each edge in `edges`."""
    found = [switches[frozenset(edge)] for edge in edges]
    return found


def require_two_edges_per_node(
    solver: Solver, undecided: nx.Graph, sure: nx.Graph, switches: Switches
) -> None:
    """Tell the solver: every node must end up with exactly two edges.

    A node's sure edges already count, so only the rest must come from its
    undecided edges.
    """
    for node in undecided:
        node_switches = switches_of(undecided.edges(node), switches)
        still_needed = ARMS_PER_TRACE - sure.degree(node)
        solver.add(PbEq([(switch, 1) for switch in node_switches], still_needed))


def whole_loop_graph(solver: Solver, switches: Switches, sure: nx.Graph) -> nx.Graph:
    """Read the solver's answer and add it to the sure edges.

    Only the undecided switches are read: that is the slow part, so it helps
    that there are few of them.
    """
    model = solver.model()
    on_edges = [
        (node_a, node_b)
        for (node_a, node_b), switch in switches.items()
        if is_true(model[switch])
    ]
    graph = nx.Graph(sure)
    graph.add_edges_from(on_edges)
    return graph


def require_exit_from_each_loop(
    solver: Solver, loops: list[set], undecided: nx.Graph, switches: Switches
) -> None:
    """Tell the solver: every small loop needs at least one edge leaving it.

    Otherwise that loop could stay shut off from the rest of the board. Sure
    edges never leave a loop, so the leaving edges are all undecided ones.
    """
    for loop in loops:
        leaving = switches_of(nx.edge_boundary(undecided, loop), switches)
        solver.add(Or(leaving))


def single_loop(board: list[str]) -> nx.Graph:
    """Find edges so every node has two and they all join in ONE loop.

    Edges we are already sure about are kept as they are. The solver decides
    the rest, but first only cares that every node gets two edges, which may
    give several small loops. Each time that happens we add the rule "every
    small loop needs an edge leaving it" and ask again, until there is one loop.
    """
    maybe, sure = narrow_edges(board)
    undecided = undecided_edges(maybe, sure)
    switches = edge_switches(undecided)
    solver = Solver()
    require_two_edges_per_node(solver, undecided, sure, switches)

    while solver.check() == sat:
        graph = whole_loop_graph(solver, switches, sure)
        loops = list(nx.connected_components(graph))
        if len(loops) == 1:
            return graph
        require_exit_from_each_loop(solver, loops, undecided, switches)
    raise ValueError("No single loop fits this board")


def part2(board: list[str]) -> int:
    """Print time once every damaged trace is filled in to make one loop."""
    loop = single_loop(board)
    repaired = redraw(board, loop)
    total = total_print_time(repaired)
    return total


def main() -> None:
    board = parse(INPUT_PATH.read_text())
    start = time.perf_counter()
    answer = part1(board)
    elapsed = time.perf_counter() - start
    print(f"Part 1: {answer} ({elapsed:.3f}s)")

    start = time.perf_counter()
    answer = part2(board)
    elapsed = time.perf_counter() - start
    print(f"Part 2: {answer} ({elapsed:.3f}s)")


if __name__ == "__main__":
    main()
