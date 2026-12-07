# Day 7, explained like you're five

## The problem

Imagine a treasure map where nobody tells you the treasure's address. Instead you get a pile of clues about where things are *compared to each other*:

- "The mailbox is at exactly spot 3,4."
- "The tree is 2 steps right and 1 step up from the mailbox."
- "The pond is exactly halfway between the tree and the swing."

You want to know where one particular thing is. Some clues are about things you don't care about, and some clues point at something that's never pinned down. Those are just noise.

## The obvious way, and why it gets awkward

You could start at the thing you want and chase clues: "to find the pond, I need the tree and the swing... to find the swing I need..." That works until a clue has to be read *backwards*.

"The tree is 2 right from the mailbox" also means "the mailbox is 2 left of the tree". If the tree is the only thing you know, the clue still tells you where the mailbox is. Same for the halfway clue: if you know the pond and the tree, you can work out the swing. Chasing clues one direction misses all of that.

## The trick: every clue is a balance equation

Give every place two secret numbers, `x` and `y`. Then each clue becomes a plain sentence about those numbers:

| Clue | Becomes |
|---|---|
| "mailbox is at 3,4" | `mailbox.x = 3` and `mailbox.y = 4` |
| "tree is 2,1 from mailbox" | `tree.x = mailbox.x + 2` and `tree.y = mailbox.y + 1` |
| "pond is between tree and swing" | `2 * pond.x = tree.x + swing.x` (same for `y`) |

An equation doesn't care which direction you read it. It's a balance scale: whatever you know, the scale tells you the missing piece. So we don't *follow* the clues. We throw them **all** onto the scale at once and ask a solver (`z3`) to find numbers that make every equation true.

The halfway clue is written `2 * pond = tree + swing` rather than `pond = (tree + swing) / 2`. That keeps everything as simple adding and multiplying, and it avoids rounding if the halfway point lands on a half step.

## Two safety checks

1. **Do the clues fight each other?** If one clue says "at 1,1" and another says "at 2,2" for the same place, no numbers can satisfy both. The solver says so, and we raise an error.
2. **Is the answer the *only* answer?** Finding *a* solution isn't enough. If the clues left room for the place to be somewhere else too, we'd be guessing. So after finding an answer, we ask the solver: "Is there any *other* answer for this place?" If yes, we raise an error. If no, it's pinned down.

The noise clues (places we don't care about) can stay loose without bothering us, because the second check only looks at the place we asked about.

## Part 1 and Part 2

They're the same question about a different place: Part 1 asks about the `SHOVEL`, Part 2 asks about `X`. So both just call `locate(instructions, name)`. Parse once, solve for whichever name you want.

## Why this is nice

- **No clue-chasing order.** Clues can appear in any order, and each can be used backwards.
- **A repeated name is fine.** Two clues about the same place are two equations, and both must hold. That's often exactly what pins down an unknown.
- **Fast.** The system is small and linear, so solving takes about a tenth of a second.

## Map of the code

- `parse_instructions`: turns each line into one of three clue types (`Absolute`, `Offset`, `Midpoint`).
- Each clue type has `equations(...)`: its own balance-scale sentences.
- `locate`: puts all the equations in a solver, finds the answer, then checks it's the only one.
- `format_point`: prints `x,y`.
