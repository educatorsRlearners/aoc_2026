# Day 3 (`solve.py`): how it works

The map is a grid of trees (`#`) and ground (`.`). Both parts count squares whose four corners are all trees. Part 1 allows only squares aligned with the grid lines. Part 2 allows any rotation.

## Parsing

`parse_grid` turns the text into a 2-D boolean NumPy array, `True` where there is a tree. It rejects characters other than `#` and `.`, and rows of different widths. An empty text gives a 0x0 grid. The grid is parsed once and passed to both parts.

## Part 1: grid-aligned squares

For each side length `s` from 1 to `min(height, width) - 1`, `count_squares_of_side` counts the squares of that size without looping over cells:

1. `edge_pairs = grid[:, :w-s] & grid[:, s:]` is `True` at `(r, c)` when row `r` has trees at both column `c` and column `c + s`. Such a row can be the top or bottom edge of a square.
2. `edge_pairs[:h-s] & edge_pairs[s:]` compares row `r` with row `r + s`. A `True` means both edges have trees at the same two columns, so all four corners are trees.
3. The number of `True` cells is the number of squares of side `s`.

`count_axis_aligned_squares` adds this up over every side length. Each side length costs one pass of vectorised array operations, so the work is roughly O(min(h, w) · h · w).

## Part 2: squares at any rotation

Looping over every possible square is wasteful. The code instead uses the fact that **two opposite corners determine a square**.

- `tree_points` converts the grid to a set of `(row, column)` coordinates, so membership tests are O(1).
- `square_corners(first, second)` treats the two trees as a diagonal. With `rise = Δrow` and `run = Δcolumn`, the other two corners are the diagonal's midpoint rotated 90° either way:
  - `A = ((row_sum - run) / 2, (col_sum + rise) / 2)`
  - `B = ((row_sum + run) / 2, (col_sum - rise) / 2)`
- The halves land on whole grid cells only when `rise` and `run` have the same parity. If they differ, the function returns `None` and the pair is skipped.
- `count_squares_any_rotation` tries every pair of trees (`itertools.combinations`). When both computed corners are also trees, it has found a square.
- Each square has two diagonals, so it is found twice. The total is divided by 2.

This counts axis-aligned squares too, so Part 2's answer includes Part 1's. The cost is O(n²) in the number of trees `n`. That is fine at this input size but would not scale to a much denser map.

## Structure

| Piece | Role |
|---|---|
| `parse_grid`, `tree_points` | input handling |
| `count_squares_of_side`, `count_axis_aligned_squares` | Part 1 logic |
| `square_corners`, `count_squares_any_rotation` | Part 2 logic |
| `part1`, `part2` | entry points taking the parsed grid |
| `main` | reads `input.txt`, prints both answers |

Every function assigns its result to a named variable before returning it, so each value can be inspected or breakpointed (a project style rule).
