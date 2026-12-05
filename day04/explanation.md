# Finding the Fewest Printer Instructions (When Some Colors Are Illegible)

Some of the most useful programming skills are not clever tricks. They are the habit of turning a fuzzy problem into a precise question. In this post I'll walk through a small Python solution to an Advent of Code puzzle and show how that habit pays off. The whole solution is about 30 lines.

## The problem, in plain terms

You have a barcode: a string of colors like `rgbrgbrgbr`. Some colors are damaged and show up as `?`, meaning illegible. You want to reprint the barcode on a printer that works like this:

1. You give it some instructions, each one a single color.
2. It repeats that list of instructions until the barcode is long enough.

Each instruction costs money, so you want the **fewest instructions** that reproduce every color you can still read. An illegible `?` can be printed as any color you like.

For `rgbrgbrgbr`, the instructions `rgb` work, so the cost is 3. For `??b?????`, the single instruction `b` works, so the cost is 1.

## Turn it into a precise question

"What's the fewest instructions?" is hard to answer by staring at a barcode. Let's turn it into a question you can check mechanically. This takes four small steps.

### 1. See what the printer does

Say you give the printer the three instructions `rvb`. It prints a copy of them, then another copy, and so on, cutting off the end once the barcode is long enough. For a barcode 8 colors long:

```
copy 1:   r v b
copy 2:   r v b
copy 3:   r v         <- cut off after 8 colors
```

Read it left to right, top to bottom, and the barcode is `rvbrvbrv`.

### 2. Look down the columns

Number the instructions from 0, the way Python numbers everything, and label each column with the instruction that prints it:

```
          instruction 0   instruction 1   instruction 2
copy 1:        r               v               b
copy 2:        r               v               b
copy 3:        r               v
```

Every column holds a single color. That's the whole trick, and it's worth saying plainly:

> **Every color in a column was printed by the same instruction, so every color in a column must be the same.**

The number of columns is the number of instructions. From here on I'll call that number `instruction_count`. In this example `instruction_count = 3`, and the cost of a barcode is the smallest `instruction_count` that works.

### 3. Run it backwards

The puzzle gives us the barcode and asks for the instructions, so we work in reverse. Take the damaged barcode `??bg?v??` and ask: could **3** instructions have printed it?

Chop the barcode into rows of 3, exactly the way the printer would have laid it out, and look at each column:

```
          instruction 0   instruction 1   instruction 2
copy 1:        ?               ?               b
copy 2:        g               ?               v
copy 3:        ?               ?
```

- **Instruction 0** column: `?`, `g`, `?`. The `?`s can be anything, so instruction 0 just needs to be `g`. Fine.
- **Instruction 1** column: `?`, `?`, `?`. Nothing readable, so any color works. Fine.
- **Instruction 2** column: `b`, `v`. One instruction can't print both `b` and `v`. **This fails.**

So 3 instructions are not enough. One broken column is all it takes.

Now try **4**:

```
          instruction 0   instruction 1   instruction 2   instruction 3
copy 1:        ?               ?               b               g
copy 2:        ?               v               ?               ?
```

- Instruction 0: only `?`, so any color. Instruction 1: `v`. Instruction 2: `b`. Instruction 3: `g`.

No column has two different colors, so 4 works. Filling in the free choice with `r` gives the instructions `rvbg`, which print `rvbgrvbg`, a match for every readable color. The puzzle says the answer for this barcode is 4, so we have the right idea.

A `?` never causes a conflict, because we're free to print it as anything. Only two *different* readable colors in one column do.

### 4. Say it precisely

Now we can state the problem without any story:

> Chop the barcode into rows of `instruction_count` colors. Find the smallest `instruction_count` where no column contains two different readable colors.

### How this maps to code

The code needs to grab one column at a time. Here is how it does that, one idea at a time.

**Idea 1: every position has a number.** Here is `??bg?v??` with its positions counted from 0:

```
position:   0  1  2  3  4  5  6  7
color:      ?  ?  b  g  ?  v  ?  ?
```

**Idea 2: each instruction prints every 3rd position.** We are testing 3 instructions, so the printer comes back to the same instruction every 3 positions. Each instruction starts at its own number, then jumps forward by 3:

| Instruction | Starts at | Then jumps by 3 | Colors it must print |
|:---:|:---:|:---:|:---:|
| 0 | position 0 | 0, 3, 6 | `?` `g` `?` |
| 1 | position 1 | 1, 4, 7 | `?` `?` `?` |
| 2 | position 2 | 2, 5 | `b` `v` |

Each row of that table is one column from the earlier pictures.

**Idea 3: Python can "start here, then jump by this much".** That is what a slice does. `barcode[start::jump]` begins at `start` and moves forward by `jump` each time:

```python
>>> barcode = "??bg?v??"
>>> barcode[0::3]
'?g?'
>>> barcode[1::3]
'???'
>>> barcode[2::3]
'bv'
```

These are the same three rows as the table.

**Idea 4: plug in the real names.** The jump is the number of instructions, `instruction_count`. The start is which instruction we are looking at, `instruction_number`. So one column is:

```python
barcode[instruction_number::instruction_count]
```

**Idea 5: the check.** The code does this for every instruction number:

1. Take its column, such as `'bv'`.
2. Remove the `?`s, because they can be any color. `'bv'` stays `'bv'`, and `'?g?'` becomes `'g'`.
3. If two different colors are left, as in `'bv'`, that instruction can't print them both. This number of instructions does not work.

If no column has two different colors, the number of instructions works.

## Step 1: Check one instruction count

Now we can write the check. For each instruction, we slice out its column and see whether it holds two different readable colors.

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
