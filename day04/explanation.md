# Finding the Fewest Printer Instructions (When Some Colors Are Illegible)

Some of the most useful programming skills are not clever tricks. They are the habit of turning a fuzzy problem into a precise question. In this post I'll walk through a small Python solution to an Advent of Code puzzle and show how that habit pays off. The whole solution is about 30 lines.

## The problem, in plain terms

You have a barcode: a string of colors like `rgbrgbrgbr`. Some colors are damaged and show up as `?`, meaning illegible. You want to reprint the barcode on a printer that works like this:

1. You give it some instructions, each one a single color.
2. It repeats that list of instructions until the barcode is long enough.

Each instruction costs money, so you want the **fewest instructions** that reproduce every color you can still read. An illegible `?` can be printed as any color you like.

For `rgbrgbrgbr`, the instructions `rgb` work, so the cost is 3. For `??b?????`, the single instruction `b` works, so the cost is 1.

## Turn it into a precise question

Start with a barcode that isn't damaged. Say you give the printer the instructions `rvb`. It prints them over and over:

```
position:  0  1  2  3  4  5  6  7
color:     r  v  b  r  v  b  r  v
```

Let's name two things:

- **`instruction_count`** is how many instructions you give the printer. Here you gave `rvb`, so `instruction_count = 3`. The cost of a barcode is the smallest `instruction_count` that works.
- **`i`** is a position in the barcode, counting from 0. In the barcode above, `i = 0` is the first `r` and `i = 4` is the second `v`.

The printer picks the instruction for position `i` using the remainder of `i` divided by `instruction_count`, which Python writes as `i % instruction_count`. With `instruction_count = 3`:

- `i = 0` gives `0 % 3 = 0`, so instruction number 0 (`r`).
- `i = 4` gives `4 % 3 = 1`, so instruction number 1 (`v`).
- `i = 6` gives `6 % 3 = 0`, so we are back to instruction number 0 (`r`).

Look at which positions are `r`: 0, 3 and 6. They are 3 apart, because the printer returns to the first instruction every 3 positions. Likewise positions 1, 4 and 7 are always `v`, and positions 2 and 5 are always `b`.

So here is the rule that drives everything:

> Positions that share an instruction must have the same color. With `instruction_count` instructions, positions `i` and `i + instruction_count` share one.

Now flip the problem around. You have a damaged barcode, and you want to know whether `instruction_count` instructions could have printed it. **Check each instruction in turn: do the positions it prints disagree?** An illegible `?` never disagrees with anything. Only two *different* readable colors on the same instruction are a problem.

Let's test the barcode `??bg?v??`:

```
position:  0  1  2  3  4  5  6  7
color:     ?  ?  b  g  ?  v  ?  ?
```

**Can 3 instructions work?** Positions 3 apart share an instruction, so:

- instruction 0 prints positions 0, 3, 6, which are `?`, `g`, `?`. One readable color, so this is fine.
- instruction 1 prints positions 1, 4, 7, which are `?`, `?`, `?`. No readable colors, so this is fine.
- instruction 2 prints positions 2, 5, which are `b`, `v`. Two different colors, so this **fails**.

One instruction can't be both `b` and `v`, so 3 instructions are not enough.

**Can 4 instructions work?** Now positions 4 apart share an instruction:

- instruction 0 prints positions 0, 4: `?`, `?`. Fine.
- instruction 1 prints positions 1, 5: `?`, `v`. Fine.
- instruction 2 prints positions 2, 6: `b`, `?`. Fine.
- instruction 3 prints positions 3, 7: `g`, `?`. Fine.

No instruction is asked to print two different colors, so 4 works. Each instruction is whatever its positions need: anything, `v`, `b`, `g`. For example `rvbg`, which prints `rvbgrvbg` and matches every readable color of the damaged barcode.

The question is now: **what is the smallest `instruction_count` where no instruction has to print two different readable colors?**

## Step 1: Check one instruction count

In Python, `barcode[n::k]` gives every `k`-th character starting at position `n`. That is exactly the positions printed by instruction number `n` when `k` is the instruction count.

```python
ILLEGIBLE = "?"

def can_print(barcode: str, instruction_count: int) -> bool:
    for instruction_number in range(instruction_count):
        printed_positions = barcode[instruction_number::instruction_count]
        readable_colors = set(printed_positions) - {ILLEGIBLE}
        if len(readable_colors) > 1:
            return False
    return True
```

Let's unpack the middle two lines:

- `barcode[instruction_number::instruction_count]` slices out the colors that one instruction must print.
- `set(...)` throws away duplicates, so `"rr?r"` becomes `{"r", "?"}`.
- `- {ILLEGIBLE}` removes the `?`, leaving only readable colors.

If more than one readable color is left, that instruction has a conflict and we return `False` immediately. If we survive every instruction, the count works.

Here it is on `??bg?v??`:

```python
>>> can_print("??bg?v??", 3)
False   # instruction 2 must print both 'b' and 'v'
>>> can_print("??bg?v??", 4)
True    # no instruction prints two different colors
```

## A bug I want you to avoid

When I first thought about this, the tempting shortcut was to compare each color with the one `instruction_count` positions later:

```python
# WRONG: looks reasonable, but misses conflicts
all(a == b or "?" in (a, b) for a, b in zip(barcode, barcode[instruction_count:]))
```

Try it on `a?b` with `instruction_count = 1`. The neighboring pairs are `(a, ?)` and `(?, b)`. Both look fine. But with one instruction, `a` and `b` are printed by the same instruction. The `?` hides the conflict.

The lesson: a wildcard doesn't behave like a normal value, so a check that only compares neighbors can be fooled. Checking everything one instruction prints, all at once with a set, fixes it.

## Step 2: Search for the fewest instructions

We want the smallest `instruction_count` that works, so we try them in order:

```python
def fewest_instructions(barcode: str) -> int:
    candidate_counts = range(1, len(barcode) + 1)
    fewest = next(count for count in candidate_counts if can_print(barcode, count))
    return fewest
```

Two details are worth noticing.

**`next()` with a generator expression** returns the first item that satisfies the condition and then stops. We never try larger counts than we need to.

**The range ends at `len(barcode)`.** That's safe because one instruction per position always works: every instruction prints exactly one position, so none can have two colors. The search is guaranteed to find an answer, and it can't loop forever.

My first version used `itertools.count(1)`, an endless counter. It worked, but it was a worse choice. It hid the fact that the answer is always bounded, and it made the code look like it could run forever. When a bounded `range` is available, prefer it.

## Step 3: Part 1 is just a sum

The first part of the puzzle gives a list of barcodes and asks for the total instructions needed:

```python
def part1(barcodes: list[str]) -> int:
    total = sum(fewest_instructions(barcode) for barcode in barcodes)
    return total
```

## Step 4: Part 2 reuses everything

Part 2 reveals that the lines were really one giant barcode that had been broken up by newlines. Because we built small, single-purpose functions, the new part is almost free:

```python
def part2(barcodes: list[str]) -> int:
    giant_barcode = "".join(barcodes)
    instruction_count = fewest_instructions(giant_barcode)
    return instruction_count
```

The rules didn't change, only the input. We join the lines and call the same function. If `fewest_instructions` had been tangled up with file parsing or summing, we would have had to untangle it first.

## A style note: name your results

You may have noticed we never write `return sum(...)` directly. We assign to a named variable, then return it:

```python
total = sum(...)
return total
```

It looks like extra typing, but it gives you a line to put a debugger breakpoint on and a value to inspect. When something goes wrong, you'll be glad you did.

## Testing against the examples

Before running on the real input, I turned every example from the puzzle into a test:

```python
@pytest.mark.parametrize(
    ("barcode", "expected"),
    [
        ("r", 1),
        ("?", 1),
        ("rg", 2),
        ("rrrr", 1),
        ("r?r?r", 1),
    ],
)
def test_edge_cases(barcode, expected):
    assert fewest_instructions(barcode) == expected
```

I also added cases the examples didn't cover, like a single color and an all-illegible barcode. Edge cases are where small bugs hide. One more useful test checks that joining matters:

```python
def test_part2_joins_before_solving():
    # Separately each line costs 1, but joined they need two instructions.
    assert part2(["r", "g"]) == 2
```

## Did it need to be faster?

Before optimizing, I measured. The real input had about 20,000 colors once joined, which sounds large for a loop that slices strings. But the answer turned out to be under 2,000, and most wrong counts fail on their first few instructions. The whole script runs in a few hundredths of a second.

This is the last lesson: **measure before you optimize**. I had an idea for a faster version that only looks at readable colors. It would have been more code for no visible benefit, so I left it out.

## Recap

1. Turn the story into a precise question: *what's the smallest `instruction_count` where no instruction has to print two different readable colors?*
2. Use slicing (`barcode[n::k]`) and sets to check the positions one instruction prints.
3. Be suspicious of wildcard values and of checks that only compare neighbors.
4. Prefer bounded searches (`range`) to endless ones.
5. Keep functions small so a changed requirement is a three-line change.
6. Test the examples and the edges, then measure before optimizing.

None of this needs advanced Python. It needs careful thinking up front, which is a skill you can practice on any problem.
