# Day 10, explained like you're five

## The problem

Picture a frozen lake split into little walled-off mazes. Each maze has a robot and somewhere to hide (a shelter). We want every robot hidden, using as few instructions as possible. Each instruction is one step: up, down, left or right.

## Step 0: turning the map into a graph

A maze picture is hard for a computer to think about, so we turn it into dots and lines. Every tile you can stand on is a dot. Two dots get a line between them if they're next door to each other. Walls (`#`) are simply left out.

`parse_region` does this with a shortcut: it asks `networkx` for a full grid that's already joined up, then keeps only the tiles that aren't walls. Now "how far is it from here to there?" is a question `networkx` can answer.

## Part 1: one robot at a time

Here you talk to each robot separately, like phoning one friend at a time.

**Do robots get in each other's way?** It seems like they might, but no. The robots are identical, so if robot A is about to bump into robot B, B can just carry on along A's route instead. Nobody cares *which* robot ends up in *which* shelter, only that every shelter is filled. So bumping never costs extra steps.

That turns the puzzle into a matching game:

1. **Make a price list.** For each robot, find how many steps it takes to reach every shelter (`instructions_to_shelters`). Stack those lists into a table with one row per robot and one column per shelter (`cost_matrix`). A shelter the robot can't reach costs "infinity", so it's never picked.
2. **Pick the cheapest pairing.** `scipy`'s `linear_sum_assignment` gives each robot its own shelter so the total steps are as small as possible (`fewest_instructions`).
3. **Multiply.** `part1` multiplies every region's total together.

## Part 2: everyone hears the same instruction

Now you have a megaphone. You shout "left!" and *every* robot goes left at once. A robot with a wall in the way just stays put. A robot already in its shelter will walk back out if it can, so the trick is getting them all inside at the *same moment*.

Each robot is in its own walled-off maze, so they never crash into each other. The hard part is that they all move together.

**The obvious way is too slow.** You could try every possible list of shouts, but the number of ways to arrange all the robots at once is enormous: up to about 580 trillion for one region. Even checking 5 million took 40 seconds without finishing.

**The trick: a smart guess about how far is left.** Look at the robot that's furthest from its shelter. Each shout moves it at most one step, so you need *at least* that many more shouts. That guess is never too big, which is what makes it safe to steer by.

`BroadcastSearch` uses that guess to explore (this is called **A\***):

1. Keep a to-do list (`frontier`) of robot arrangements, best-looking first. "Best-looking" means shouts already sent plus the guess for shouts still needed.
2. Take the best one. If every robot is in a shelter (`all_sheltered`), you're done, and it's guaranteed to be the fewest shouts.
3. Otherwise, try all four shouts (`queue_every_broadcast`) and add the new arrangements to the list.
4. Skip any arrangement already reached with fewer shouts (`reached_sooner`), so no work is repeated.

Because the guess points the search the right way, it checks at most about 150,000 arrangements per region instead of trillions, and solves the whole input in about 2 seconds.

## The algorithms

| Algorithm | Where | Job | Cost |
|---|---|---|---|
| Breadth-first search | Part 1 | Steps from a robot to every tile | O(tiles) per robot |
| Multi-source shortest paths | Part 2 | Steps from every tile to its shelter | O(tiles), once |
| Jonker–Volgenant (Hungarian family) | Part 1 | Cheapest robot→shelter pairing | O(n³) |
| A* with a farthest-robot guess | Part 2 | Fewest shared instructions | About 150,000 states per region here |

**Breadth-first search (BFS)** (`nx.single_source_shortest_path_length`). Like ripples in a pond: start at the robot, visit everything 1 step away, then 2 steps away, and so on. Every step costs the same, so the first time a ripple reaches a tile, it got there by a shortest path.

**Multi-source shortest paths** (`nx.multi_source_dijkstra_path_length`). Drop a pebble on *every* shelter at once. The ripples spread together, and each tile learns its distance to the nearest shelter. Each maze has exactly one shelter, so the nearest one is the robot's own. The function is Dijkstra's algorithm, which handles steps of different costs; with every step costing 1, it gives the same answers as BFS.

**The assignment problem** (`scipy`'s `linear_sum_assignment`). Trying every robot-to-shelter pairing would take n! tries: 12 robots means about 479 million. scipy uses a faster relative of the **Hungarian algorithm** (Jonker–Volgenant). It gives each robot and shelter a "price", then fits robots in one at a time, sometimes shuffling earlier robots along a chain (an *augmenting path*) to make room. The prices guarantee the final total is the smallest possible, in O(n³) time.

**A\* search** (`BroadcastSearch`). A *state* is where every robot is at once. Each shout leads to a new state, and we want the shortest path to a state with everyone sheltered. The states are made up as the search reaches them, never built all at once. Plain BFS would spread out evenly in every direction; A* explores the most promising state first, scored by:

> **f = g + h**: shouts already sent (g) + a guess of how many more are needed (h)

The guess h is the farthest robot's distance from its shelter (`fewest_instructions_left`). It is:

- **Admissible (never too big):** that robot needs at least h more steps, so A* can't stop early on a worse answer. The first all-sheltered state taken off the to-do list is optimal.
- **Consistent:** one shout changes h by at most 1, so once a state is processed, it never needs revisiting.

The to-do list is a min-heap (`heapq`), which can't change an entry's priority. When a quicker route to a state turns up, the code pushes a fresh entry and records the better count in `fewest_sent`. The old, slower entry is skipped when it comes off the heap (*lazy deletion*: the "stale entry" check in `search`).

## Map of the code

- `parse_region` / `parse`: map text turns into a maze graph plus the robot and shelter spots.
- `instructions_to_shelters` / `cost_matrix` / `fewest_instructions`: Part 1's price list and cheapest pairing.
- `move_robot` / `broadcast`: one step for one robot, then one shout for every robot.
- `move_table`: works out every tile's next tile for each shout once, so the search just looks moves up.
- `BroadcastSearch`: Part 2's A* search.
- `part1` / `part2`: multiply the per-region answers.
- `print_timed` / `main`: run both parts and print answers with timings.
