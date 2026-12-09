### Day 9: Peaceful Parlor

- problem
  - grid of tiles: `#` is an obstruction, `.` is a damaged trace, and the rest are traces
    - `|` and `-` are straight, `F`, `7`, `L`, `J` are corners
  - every non-`#` tile is a trace, and every trace connects in **exactly 2 directions**
  - each trace costs `base * (1 + row + 1000 * col)` to print
  - part 1: fill in every `.` that can only be one shape, add up the cost of all known traces
  - part 2: fill in **every** `.` so that all the traces form a single closed loop, add up the cost

- what "connecting" means
  - connections are **mutual**: if a tile points right, the tile to its right has to point left
    - ex. `|-|` is not allowed, the `-` points left into a `|` that doesn't point back
    - ex. `-|` is not allowed either, the `-` points right but the `|` doesn't point left
  - so for every edge between two neighbours, either both connect across it or neither does
  - an edge into `#` or off the board never connects

- representation
  - directions are `(drow, dcol)` tuples, so the opposite of `(drow, dcol)` is just `(-drow, -dcol)`
  - `traces` maps each shape to its set of 2 directions, ex. `traces["F"] = {(1,0), (0,1)}` (down, right)
    - this dict replaces the whole case table, the code never does `if ch == "F"`

- part 1: constraint propagation (`find_possible_trace` + `solve_grid`)
  - **ambiguity means skip, not guess**
    - the example's final board still has `.` in it, so we're not solving the whole board, only placing shapes that are forced
    - guessing + backtracking would give *a* full board, and would count traces we can't actually prove
  - for one `.` cell, look at its 4 neighbours and put each direction into one of 3 buckets
    ```
    neighbour                       bucket
    off the board or #              cant
    .                               unknown (neither set)
    trace that points back at me    must
    trace that doesn't point back   cant
    ```
    - a known trace is never "unknown": it either points back or it doesn't
    - this was my bug: I only had the `must` case for traces, so a trace that didn't point back got treated like a `.`
      - ex. `(1,0)` in the first example came out as `['|', 'L']` instead of just `L`, because the `F` below it doesn't point up
  - filter the 6 shapes, a shape is a candidate when
    - **everything in `must` is in the shape** (`must.issubset(trace_must)`)
      - the shape covers every connection we know is there
      - not the other way around: `trace_must ⊆ must` only fires when both directions are already confirmed, and misses the top-left corner (`must` is empty, `cant = {up, left}`, answer is `F`)
    - **nothing in `cant` is in the shape** (`cant.isdisjoint(trace_must)`)
      - the shape doesn't reach anywhere it can't go
    - you need both: ex. `must = {right}` leaves `-`, `F`, `L`, only `cant` can narrow that down
  - exactly 1 candidate &rightarrow; place it, otherwise leave it for later
  - placing a cell can make an earlier cell solvable (ex. the `-` between `F` and `7`), so keep sweeping the unsolved cells until a full sweep changes nothing
  - walking through the first example by hand
    ```
    (0,0): up, left off the board -> cant = {up, left}             -> only F
    (0,2): up off the board, right is # -> cant = {up, right}      -> only 7
    (0,1): F points right at me, 7 points left at me
           -> must = {left, right}                                 -> only -
    ```
  - resources (`N` = number of cells):
    - runtime: $O(N)$ per sweep, $O(N^2)$ worst case if every sweep only solves 1 cell (in practice it's a handful of sweeps)
    - space: $O(N)$ for the unsolved list and the changelog

- part 2: backtracking search (`try_to_close_system`)
  - part 1's rules only guarantee each **cell** is valid, not the **board**
    - if every cell connects to exactly 2 neighbours that connect back, following the connections always brings you back to the start
    - so a full, locally valid board is always made of closed loops, but nothing says there's only **one**
    - ex. a 2x2 block of `.` filled as
      ```
      F7
      LJ
      ```
      every cell is happy, but it's its own tiny loop
  - so now ambiguity means **guess and backtrack**
    - start from the part 1 result, all those deductions still hold
    - guess a shape for a `.`, run `solve_grid` again (one guess usually forces a bunch of other cells), recurse
    - if the recursion fails, undo everything that guess caused and try the next shape
      - `solve_grid` returns a changelog of `(row, col, old_value)` so `unsolve_grid` can roll it back
      - the guessed cell isn't in the changelog (it was set outside `solve_grid`), so reset it separately &rightarrow; I missed this at first, a failed guess stayed on the board
    - if **every** shape fails for that cell, return `False` right away
      - the cell has to be *something*, so if nothing works this whole branch is dead
      - I originally kept scanning other cells after this, which is both wasteful and wrong (with the bug above, it carried on with a bad guess still on the board)
  - checking the finished board (`is_closed`): the walk
    - every trace has 2 ways out, one is where you came from, take the other
    - pick any trace, step out, keep going until you're back at the start, counting cells
    - one loop &lArr;&rArr; count == number of non-`#` cells
    - ex. `F-7 / |#| / L-J`: walk visits 8 cells, there are 8 non-`#` cells &rightarrow; one loop
    - bug I had: computed the walk but still returned the old "no `.` left" check, so the walk did nothing

- first attempt at part 2: check for one loop only at the end
  - correct on all the examples, but on the real input it didn't finish in 5 minutes
  - real input: 140x140, 576 `#`, 13226 `.` &rightarrow; part 1 propagation leaves 1848 `.` (in 0.08s)
  - instrumented run:
    ```
    [  25.0s] depth=197  '.' left=937
    [  30.0s] depth=405  '.' left=0      <- first full board
    [ 300.0s] depth=403  '.' left=0      ~140k full boards built and rejected by is_closed
    ```
  - what was happening: an early guess (around depth 22) closed a tiny loop, but nothing noticed until the board was full
    - so it tried every combination of the last few cells around depth 400, all doomed because the tiny loop was already locked in higher up
  - memory was flat at 20MB the whole time: one grid mutated in place, changelogs are disjoint so together they hold at most the 1848 unknown cells
    - contrast with day 8's brute force, where memory grew every step &rightarrow; there it blew up memory, here it only blows up time

- solution: prune early + pick the most constrained cell
  - **reject small loops the moment they close** (`closes_small_loop`)
    - a loop is only allowed to close if it contains every non-`#` cell
    - after a guess + `solve_grid`, walk from every newly placed cell (the guess + the changelog)
      ```
      step out through either of the cell's 2 connections
      repeat:
          step forward, length += 1
          back at start?  -> a loop just closed, return length < total (True = too small, reject)
          on a "."?       -> path is still open, return False (fine)
          otherwise       -> take this cell's other direction
      ```
    - only newly placed cells need checking: any loop that closes now must go through one of them, otherwise it would have closed (and been checked) earlier
    - one direction is enough: on a loop, either direction comes back; on an open path, either direction hits a `.`
    - can't loop forever in the middle: coming back to a cell other than the start would need that cell to have 3 connections
    - doesn't modify anything, it's a yes/no question, `try_to_close_system` does the undo
  - **guess on the cell with the fewest candidates**
    - scan all `.`, keep the one with the fewest candidates
    - a cell with 0 candidates is caught immediately &rightarrow; return `False`
    - keeps the tree narrow, only affects speed, not correctness
  - result: 1848 unknown cells, finishes in ~5s (vs not finishing in 5 min)
  - `is_closed` is technically redundant now
    - every loop gets checked when it closes, so the first full board the search reaches is already a single loop
    - confirmed: on all 4 inputs it ran exactly once and returned `True`
    - kept as a cheap safety net (also covers the part 1 deductions, which run before the search and aren't loop-checked)

- why the search is correct (even though guesses can be wrong)
  - **never accepts a wrong answer**: every shape fits its neighbours, no small loop survives, the board is full &rightarrow; that's exactly one big loop
  - **never throws away the right answer**, every rejection is justified
    - a cell with 0 candidates can't be filled, so no solution down this branch
    - a closed small loop can't be undone by later cells (its cells already used both connections), so no solution down this branch
    - `solve_grid` only places forced shapes
    - every candidate of the chosen cell gets tried before giving up
  - so if a solution exists, it's found, and AoC implies it's unique

- resources (`N` = number of cells, `U` = unknown cells after part 1):
  - runtime: exponential in `U` in the worst case (it's a search), each call is $O(N)$ for the scan + `solve_grid` + the loop walks
    - pruning is what makes it practical, not the per-call cost
  - space: $O(N)$ for the grid + changelogs, recursion depth $\leq U$ (each level fills at least 1 cell)
    - hit ~400 deep on my input, so `sys.setrecursionlimit` is raised above python's default of 1000

- testing setup
  - `testdata/example_<k>_part_<p>_solved.txt`: first line is `<input file> <expected time>`, then the solved grid
  - `run_tests(part, solve)` globs the files for that part, runs `solve` on each input, and diffs the grid + score
    - check the grid before the score: a wrong grid can't give the right score, and the diff tells you which cell went wrong
