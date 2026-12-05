"""Tests for day04, built from the examples in puzzle.md (no puzzle text copied here)."""

from __future__ import annotations

from pathlib import Path

import pytest

from solve import fewest_instructions, can_print, parse_barcodes, part1, part2

PUZZLE_MD = Path(__file__).with_name("puzzle.md")
EXAMPLE_START = "For example:"
EXAMPLE_END = "Because of the damage"

PART2_START = "originally given this document:"
PART2_DOCUMENT_END = "Removing the extra whitespace"
PART2_BARCODE_END = "You still need to find"
PART2_EXAMPLE_COST = 16

# Costs stated in the puzzle text, in the order the barcodes appear.
EXAMPLE_COSTS = [3, 2, 5, 4, 1, 1]
EXAMPLE_TOTAL = 16


@pytest.fixture(scope="module")
def example_barcodes() -> list[str]:
    text = PUZZLE_MD.read_text()
    after_start = text.split(EXAMPLE_START, 1)[1]
    example_block = after_start.split(EXAMPLE_END, 1)[0]
    barcodes = parse_barcodes(example_block)
    return barcodes


def test_example_barcodes_are_found(example_barcodes):
    assert len(example_barcodes) == len(EXAMPLE_COSTS)


def test_each_example_cost(example_barcodes):
    costs = [fewest_instructions(barcode) for barcode in example_barcodes]
    assert costs == EXAMPLE_COSTS


def test_example_total(example_barcodes):
    assert part1(example_barcodes) == EXAMPLE_TOTAL


def test_example_instructions_reproduce_barcode():
    assert can_print("?rv", 2)
    assert can_print("??bg?v??", 4)
    assert not can_print("??bg?v??", 3)


@pytest.mark.parametrize(
    ("barcode", "expected"),
    [
        ("r", 1),
        ("?", 1),
        ("rg", 2),
        ("rgrg", 2),
        ("rrrr", 1),
        ("rgb", 3),
        ("r?r?r", 1),
    ],
)
def test_edge_cases(barcode, expected):
    assert fewest_instructions(barcode) == expected


def test_empty_list_costs_nothing():
    assert part1([]) == 0


@pytest.fixture(scope="module")
def part2_example() -> tuple[list[str], str]:
    text = PUZZLE_MD.read_text()
    after_start = text.split(PART2_START, 1)[1]
    document, rest = after_start.split(PART2_DOCUMENT_END, 1)
    giant_block = rest.split("long barcode:", 1)[1].split(PART2_BARCODE_END, 1)[0]
    lines = parse_barcodes(document)
    giant_barcode = giant_block.strip()
    return lines, giant_barcode


def test_part2_joined_lines_form_the_giant_barcode(part2_example):
    lines, giant_barcode = part2_example
    assert "".join(lines) == giant_barcode


def test_part2_example(part2_example):
    lines, _ = part2_example
    assert part2(lines) == PART2_EXAMPLE_COST


def test_part2_single_line_matches_part1_cost():
    assert part2(["??bg?v??"]) == 4


def test_part2_joins_before_solving():
    # Separately each line costs 1, but joined they need two instructions.
    assert part2(["r", "g"]) == 2
