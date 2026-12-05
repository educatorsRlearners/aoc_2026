"""Day 4: Perilous Pier.

The printer repeats its list of instructions (one color each) until the barcode
is long enough. A '?' is illegible, so it may be printed as any color.

Part 1: for each damaged barcode, find the fewest instructions that reproduce
every readable color; sum them.
Part 2: the lines are really one giant barcode; find its fewest instructions.
"""

from __future__ import annotations

from pathlib import Path

ILLEGIBLE = "?"
INPUT_PATH = Path(__file__).with_name("input.txt")


def parse_barcodes(text: str) -> list[str]:
    """Split the puzzle text into barcodes, one per non-blank line."""
    barcodes = [line.strip() for line in text.splitlines() if line.strip()]
    return barcodes


def can_print(barcode: str, instruction_count: int) -> bool:
    """True if `instruction_count` instructions can print every readable color.

    The printer repeats its instructions, so instruction number n prints
    positions n, n + instruction_count, n + 2 * instruction_count, and so on.
    That is the slice `barcode[n::instruction_count]`. One instruction prints
    one color, so each slice may hold at most one distinct readable color.

    >>> can_print("r?g?", 2)  # instruction 0 would have to print 'r' and 'g'
    False
    >>> can_print("r?g?", 3)
    True
    """
    for instruction_number in range(instruction_count):
        printed_positions = barcode[instruction_number::instruction_count]
        readable_colors = set(printed_positions) - {ILLEGIBLE}
        if len(readable_colors) > 1:
            return False
    return True


def fewest_instructions(barcode: str) -> int:
    """Smallest number of instructions that can print the barcode.

    Tries 1, 2, 3, ... and stops at the first count that works. The search
    always ends by `len(barcode)`: with one instruction per position, no
    instruction prints more than one color, so nothing can conflict.

    >>> fewest_instructions("r?g?")
    3
    """
    candidate_counts = range(1, len(barcode) + 1)
    fewest = next(count for count in candidate_counts if can_print(barcode, count))
    return fewest


def part1(barcodes: list[str]) -> int:
    """Total instructions needed to reprint every barcode, each on its own."""
    total = sum(fewest_instructions(barcode) for barcode in barcodes)
    return total


def part2(barcodes: list[str]) -> int:
    """Fewest instructions for the one giant barcode the lines make up.

    The newlines were a mistake, so join the lines and solve it as one barcode.
    """
    giant_barcode = "".join(barcodes)
    instruction_count = fewest_instructions(giant_barcode)
    return instruction_count


def main() -> None:
    text = INPUT_PATH.read_text()

    barcodes = parse_barcodes(text)
    print(f"Part 1: {part1(barcodes)}")
    print(f"Part 2: {part2(barcodes)}")


if __name__ == "__main__":
    main()
