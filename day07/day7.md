### Day 7: Lava Flows

- problem
  - each line places a named location in one of 3 ways
    - `P is at x,y`
    - `P is dx,dy from Q`
    - `P is between Q and R` (exact midpoint)
  - part 1: find `SHOVEL`, part 2: find `X`

- first attempt: topological sort (`day7_attempt.py`)
  - general idea
    - treat each line as "`P` is computed from its refs" &rightarrow; dependency graph with edges `ref -> P`
    - in-degree of `P` = number of refs it needs (1 for `from`, 2 for `between`, 0 for `at`)
    - Kahn's algorithm: start from the `at` locations, compute a location once all of its refs are known
  - this works for part 1 because the chain leading to `SHOVEL` happens to be clean
  - why it breaks for part 2
    - `X` is **never on the left side** of any line, it only shows up as `GDKSGJ is between X and D`
      - so you have to go backwards: if you know `GDKSGJ` and `D`, you can recover `X`
      - the statements aren't one-directional, they're equations
        - `P = Q + d` is the same as `Q = P - d`
        - `2P = Q + R` is the same as `Q = 2P - R`
    - ~200 names are defined **more than once**, ex.
      - `GDKSGJ is between QJWK and D`
      - `GDKSGJ is between X and D`
      - `commands[id] = ...` overwrites, so only the last definition survives
      - `degrees[id] += ...` adds up across both lines, so `GDKSGJ` waits on 4 parents (including `X`, which is never resolved) &rightarrow; never hits 0
  - patching it with undirected propagation still isn't enough
    - i.e. repeatedly find any equation with exactly 1 unknown and solve for it
    - this stalls: every equation left over has 2+ unknowns
    - the two `GDKSGJ` lines can't be solved individually, but **subtracting them** cancels `GDKSGJ` and `D`
      - $(2G - QJWK - D) - (2G - X - D) = 0$ &rightarrow; $X = QJWK$
    - **"combining equations so unknowns cancel" is just solving a linear system**

- solution: system of linear equations
  - every line becomes a linear equation
    - `P is at x,y` &rightarrow; $P = (x, y)$
    - `P is dx,dy from Q` &rightarrow; $P - Q = (dx, dy)$
    - `P is between Q and R` &rightarrow; $2P - Q - R = 0$ (move the halving to the other side so everything stays an integer)
  - lay it out as a table, `A @ positions = b`
    - one **column** per location name, `col[name]` gives you its column number
    - one **row** per input line, and each cell is how much that location counts in that line's equation
    - `b` holds the right-hand side
    - ex. for the example input
      ```
                               A   B   C   D   E  ...  |  b
      A is at 10606,13707      1                       |  (10606, 13707)
      B is +17,-161 from A    -1   1                   |  (17, -161)
      D is between E and B        -1       2  -1       |  (0, 0)
      ```
  - `b` has 2 columns (x and y)
    - x and y never interact, the **coefficients are the same for both axes**, only the right-hand numbers differ
    - so it's really 2 systems sharing the same `A`, solved at once
  - careful with which rows mean what
    - rows of `A` and `b` &rightarrow; input lines
    - rows of `positions` &rightarrow; location names
    - so the answer is `positions[col["X"]]`
  - solving: `np.linalg.lstsq` instead of `np.linalg.solve`
    - `A` isn't square (number of lines $\neq$ number of names)
    - some locations are never pinned down (ex. `G is +0,-0 from H`: G and H can be anywhere as long as they're together)
    - `solve` needs exactly 1 solution, `lstsq` picks one of the many valid ones
      - locations like `G`/`H` come out as arbitrary values, but `X` is the same in **every** valid solution, so it comes out correct
    - `round` at the end because of float noise
  - resources (`L` lines, `N` names):
    - runtime: $O(L \cdot N)$ to build `A`, then the solve is roughly $O(L \cdot N^2)$
    - space: $O(L \cdot N)$ for the dense matrix
