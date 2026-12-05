"""Day 4: Perilous Pier.

Part 1: for each damaged barcode, find the fewest printer instructions that
reproduce every readable color when repeated; sum them.
Part 2: the lines are really one giant barcode; find its fewest instructions.
"""

from __future__ import annotations

from pathlib import Path

ILLEGIBLE = "?"
INPUT_PATH = Path(__file__).with_name("input.txt")


def parse_barcodes(text: str) -> list[str]:
    """One barcode per non-blank line."""
    barcodes = [line.strip() for line in text.splitlines() if line.strip()]
    return barcodes


def can_print(barcode: str, instruction_count: int) -> bool:
    """True if `instruction_count` instructions can print every readable color.

    The printer repeats the list, so instruction number i % instruction_count
    prints position i. Positions that share an instruction must therefore agree
    on their readable colors; an illegible '?' can be printed as anything.
    """
    for instruction_number in range(instruction_count):
        printed_positions = barcode[instruction_number::instruction_count]
        readable_colors = set(printed_positions) - {ILLEGIBLE}
        if len(readable_colors) > 1:
            return False
    return True


def fewest_instructions(barcode: str) -> int:
    """Smallest instruction count that works; one per position always does."""
    candidate_counts = range(1, len(barcode) + 1)
    fewest = next(count for count in candidate_counts if can_print(barcode, count))
    return fewest


def part1(barcodes: list[str]) -> int:
    """Total instructions needed to reprint every barcode."""
    total = sum(fewest_instructions(barcode) for barcode in barcodes)
    return total


def part2(barcodes: list[str]) -> int:
    """Fewest instructions for the single barcode the lines add up to."""
    giant_barcode = "".join(barcodes)
    instruction_count = fewest_instructions(giant_barcode)
    return instruction_count


def main() -> None:
    text = INPUT_PATH.read_text()
    if not text.strip():
        print(f"No input found in {INPUT_PATH}; add puzzle input before running.")
        return

    barcodes = parse_barcodes(text)
    print(f"Part 1: {part1(barcodes)}")
    print(f"Part 2: {part2(barcodes)}")


if __name__ == "__main__":
    main()
