# Advent of Code 2026

Python 3.12, managed with uv. Run code with `uv run`, add libraries with `uv add` (networkx, numpy, sympy, z3-solver are fine).

## Layout

- `dayNN/puzzle.md`, `dayNN/input.txt`, `dayNN/example.txt`: pasted by me, gitignored. Never commit them, never copy puzzle text or input into other files.
- `dayNN/solve.py`: defines `part1` and `part2`, reads `input.txt` when run directly. Parts may take parsed input (e.g. day 1 passes a `Counter`) so the text is parsed once.
- `dayNN/test_solve.py`: pytest tests built from the examples.

## Code style

- **Never return an expression directly.** Don't write `return prod(...)`, `return sorted(...)`, `return a + b`, etc. Assign the result to a descriptively named variable on its own line, then `return` that variable. It gives a line to set a breakpoint on and a value to inspect. The only exception is returning a bare name or literal.

## Workflow per day

I work in stages. Do only the stage I've reached, then stop and wait.

1. **Puzzle text.** I add the Part 1 text to `dayNN/puzzle.md`. Solve against the examples in that text only. `input.txt` may be empty at this point; don't run on it, and don't report an answer from an empty file.
2. **Part 1 input.** I add the input to `input.txt`. Run Part 1 on it and print the answer and runtime.
3. **Part 2 text.** Once I have the Part 1 answer, I add the Part 2 text to `puzzle.md`. Re-read the whole file before coding. Part 2 may extend Part 1, change its rules, or be a different problem on the same input, so don't assume Part 1's code or rules carry over. Solve against the Part 2 examples.
4. **Part 2 input.** If Part 2 needs new or changed input, I update `input.txt`. Run Part 2 on it and print the answer and runtime.

Until a stage's text and input exist, implement only what the current stage covers; leave the rest unimplemented.

## How to solve a puzzle

Have @docs/SOFTWARE_ENGINEER.md write the solutions (`solve.py` and `test_solve.py`) by following the steps below.

1. **Rules first.** Before writing code, restate the rules as a short numbered list and name anything ambiguous (indexing, inclusive ranges, 4 vs 8 neighbours, when to stop). Use the examples to settle each ambiguity.
2. **Examples become tests.** Turn every example, including intermediate values the text shows, into a test in `test_solve.py`. Run `uv run pytest dayNN` and pass all of them before running on the real input.
3. **Check the scale.** Before Part 2, measure the input and estimate whether brute force can finish. If it can't, look for patterns in my actual input (cycles, repeats, symmetry, special values) and confirm them with a quick script before relying on them.
4. **Answer, then stop.** Print the answer and the runtime. Don't submit anything; I'll do that.
5. **If I say the answer is wrong** (with too high or too low), don't tweak the same code. Recheck the rules against the text, then try a different approach, and use the hint to sanity-check the new answer.
6. **Refactor.** After a part passes its tests and (when its input is present) produces an answer, have @docs/REVIEWER.md refactor the code, then rerun the tests.

## Approach hints from me

When I suggest a library or technique ("try using the collections library", "we should try a graph-based solution", "use z3", "try dynamic programming"), treat it as a direction for the solution, not a passing remark.

- **Use it.** Build the solution around the suggestion, even if you'd have picked something else. If it's a library, use its idiomatic tools (e.g. `collections.Counter`, `deque`, `defaultdict`). If it's a technique, model the problem that way (e.g. nodes and edges for a graph, with `networkx` where it fits).
- **Check feasibility first.** If the hint clearly can't work for this puzzle (wrong problem shape, too slow at the input's scale), say so briefly with the reason, then propose the closest alternative. Don't silently ignore it.
- **Applies to the current stage only.** A hint given for Part 1 doesn't bind Part 2 unless I say so; re-evaluate against the Part 2 text.
- **Mention it.** In the rules-first restatement and in the final summary, note which hint you applied and how.
- **Tests still come first.** The hinted approach must pass the example tests before running on `input.txt`. If a hint arrives after a working solution exists, keep the old tests and rework the implementation to match.