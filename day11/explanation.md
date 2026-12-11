# The Warehouse Machine, Explained Simply

## The machine

Imagine a machine with a single box that holds one whole number. That box is called the **accumulator**, or **acc**.

The machine reads a list of instructions from top to bottom. There are only two kinds:

- **Add:** put a number into the box by adding something to what is already there.
- **Flip:** replace the number with "some fixed number minus the current number."

Each instruction can also have a condition, like "only do this if the number in the box is less than 500" or "only if it is greater than 500." If the condition is false, the machine skips that instruction and moves on.

## Part 1: follow the recipe

Part 1 gives the machine the item number **2026** and says: start the box at 2026, follow every line, and read the box at the end. That final number is the location ID.

There is no puzzle trick here. It is just following a recipe: check the condition, do the addition or flip if allowed, then move to the next line. Do this once and you get **25,520,871**.

## Part 2: run the film backwards

The manual reveals that the machine really works the other way around: you give it a **location ID**, and it gives you the **item number** stored there.

Now the question is: which starting numbers finish with **2026** in the box? Location IDs can be any whole number, including negatives, so trying every possibility is hopeless.

The trick is to **play the instructions backwards**.

Every instruction, when it actually runs, is reversible:

- If the instruction added something, going backwards subtracts it.
- If the instruction did "X minus the box," doing it again undoes it, because that move is its own opposite.

So we start at the finish line, with the box holding 2026. Then we walk up the list from the bottom to the top.

For each instruction there are two possibilities:

1. **It ran.** We undo it, and write down that the number before it must also have passed the condition.
2. **It was skipped.** Then the number before it was already the target, and it must have *failed* the condition.

Each possibility gives us a **range of numbers**, not just one number. For example, "anything from 90 to 100" can be written down in one go instead of listing eleven separate values.

As we move upwards, we collect these ranges, join any that touch or overlap, and carry them along. At the top of the list, the ranges describe every starting location ID that ends at 2026.

## Why not brute force or a solver?

A solver like z3 is good at finding *one* answer. Here we need to *count all* answers, and there are about **273 trillion** of them. Finding them one at a time would take far too long.

The range trick avoids that entirely. Instead of listing answers, we count how many whole numbers each range contains and add those counts together.

For the small example, this gives exactly the 40 location IDs listed in the puzzle. For the real input, it gives **272,529,317,729,202** in well under a second.

## What about saving the output of each instruction?

This is a natural idea, so it helps to separate three versions of it.

### Version 1: save the numbers from one run

When we run Part 1, the box changes 164 times. We could easily write down every value after every instruction. That is only 164 numbers, so it is cheap.

But those numbers are just the story of **one** starting value. Another starting value takes a different route through the list, especially when a condition sends it down a different branch. It is like following one ant through a maze and writing down every step it took: that tells you about that ant, not about every entrance that leads to the middle.

The 164 numbers are also *middle* values, not starting location IDs. Part 2 needs starting values whose **last** value is 2026.

### Version 2: save every answer as its own number

Another idea is to run the machine for every possible starting value and save each start that ends at 2026.

That would work in principle, but the answer list has about **272,529,317,729,202** entries. Just storing them as ordinary 8-byte numbers would take several petabytes. And because location IDs have no upper or lower limit, there is no natural place to stop searching.

So this is not a matter of writing a faster loop. The list itself is too big to hold.

### Version 3: save a set at every step

This is the version we actually used.

Instead of saving one output per instruction, we save the **whole set of values that could still reach 2026**. A set can be written as ranges. For example, instead of listing eleven separate numbers from 90 to 100, we write down the range “90 to 100.”

As we walk backwards, one range splits into at most two ranges: one for “the instruction ran” and one for “the instruction was skipped.” Then we join ranges that touch or overlap, so the collection stays small.

At its largest, the set held **121,606 ranges**. That is a few megabytes at most, not petabytes. So we *are* saving the output at each instruction — we are just saving **ranges of possible outputs**, not one number per run.

The big question changes from:

> “What value came out of this instruction?”

to:

> “What values could still be here and eventually finish at 2026?”

That change is what makes Part 2 practical.

## Wait — does “path” mean we need a graph?

No. “Path” here just means the journey of **one starting number** through the instruction list. It is not a graph problem.

The program is a straight line: every run starts at the first instruction and visits all 164 instructions in order. It never jumps backwards, skips over lines permanently, or revisits anything. There is no route to search for with a graph algorithm.

The only choices are the 85 conditional instructions. Each one may run or be skipped, so a single run makes up to 85 yes/no choices. If we drew every combination as branches, there could be up to `2^85` routes — an enormous number, and most of them would not help us count the answers.

Our method goes the other way: start at the target 2026 and work upwards, keeping ranges of values instead of routes. If you really want a graph picture, imagine 164 layers, one per instruction, where each node is a range of values. An edge connects a range to the range it came from. That is exactly the range method, just drawn as a picture. It does not need BFS, DFS, or any other graph search.

A graph would be the right tool for a maze, a road network, or a program that can loop and jump around. This program has none of those things.

## A final summary

- **Part 1:** put 2026 into the machine once and read the single answer.
- **Part 2:** find every starting value that ends at 2026.
- **One run’s intermediate values:** cheap to save, but they describe only one run’s history.
- **Every answer as an individual number:** far too much data — several petabytes.
- **Every answer as merged ranges:** compact, exact, and fast.
- **“Path” is just a metaphor:** the instruction list is a straight line, not a graph to search.

For the real input, the range method finds and counts all **272,529,317,729,202** location IDs in well under a second.


