### Day 12: Unfathomable Workshop

- problem
  - every room type (single character, case-sensitive) comes with **2 diagrams**, both square
    - recursive mode: a grid of **room names**, i.e. "if you replace me, put these rooms here"
    - mundane mode: a grid of `#` / `.`, the actual floor plan of the room
  - start with room `T` in recursive mode, do **8 recursive expansions**, then deploy everything in mundane mode
  - find the fewest steps (up/down/left/right only) from **any** `.` in the leftmost column to **any** `.` in the rightmost column
  - only one part this time

- what an expansion actually is
  - **replace every letter on the map with that room's name grid**, the map is still letters, just 5x wider and taller (example)
  - ex. top-left 2x2 of `T`'s name grid
    ```
    9 2        9 -> 92229    2 -> 92299
    2 9             ttt9t         222t2
                    t2ttt         222t2
                    t9t29         9t222
                    9tt9t         29229
    ```
    becomes a 10x10 patch: the `9` block next to the `2` block, then the `2` block next to the `9` block
    - matches the top-left corner of the "after a single recursive expansion" map in the puzzle
  - mundane deployment is the exact same substitution, except each letter gets replaced by its **floor plan** instead of its name grid
    - letters &rightarrow; letters (expansion, x8), letters &rightarrow; walls/floor (mundane, x1, at the very end)
  - the examples in the puzzle are checkpoints for different depths
    - the 25x25 map with the 40-step path = **0 expansions**, `T`'s name grid deployed directly
    - 19472200 = the full 8 expansions

- why brute force is hopeless
  - the example is 5x5 rooms, my input is **36 rooms, 19x19**
    ```
                                 example (5)            input (19)
    names after 8 expansions     5^9  = 1,953,125       19^9  ≈ 3.2 * 10^11   per side
    final map                    5^10 = 9,765,625       19^10 ≈ 6.1 * 10^12   per side
    ```
  - example final map is already ~95 trillion cells, can't even hold the **name** grid after 8 expansions (~3.8 TB for the example)
  - so we can't build any version of the map past a few expansions, need to work with the structure instead

- the doors (what the text says vs. what the input gives you)
  - text: "every room deployed in mundane mode has a **single opening along each of its four outer walls**; these act as doorways through which adjacent rooms can be accessed"
    - guarantees exactly 1 opening per side
    - does **not** say where on the side it is
  - input: checked every room, the opening is always at the **middle** of the side (index 9 of 19, index 2 of 5 in the example)
    ```
    L = (mid, 0)    R = (mid, n-1)    U = (0, mid)    D = (n-1, mid)
    ```
    - this is a property of the input, not a rule &rightarrow; worth an `assert` while parsing
  - consequence: **doors of neighbouring rooms always line up**
    - `R` door of room `(r, c)` is the cell right next to the `L` door of room `(r, c+1)`, crossing between rooms always costs exactly 1
  - what is **not** guaranteed: getting from one door to another **inside** a room
    - ex. example room `9`, no door reaches any other door, every door leads into a tiny dead-end pocket
      ```
      ##.##    top door: cell below is #
      ###.#
      ..#..    left / right door: small pockets
      #.###
      ##.##    bottom door: cell above is #
      ```
    - so room `9` is basically a solid wall, `T` on the other hand connects all 4 doors

- general idea: summarize rooms as door-to-door tables
  - once you know how far apart a room's 4 doors are, you never need its `#` / `.` again
    - the room becomes a black box with 4 doors and a 4x4 table of distances
  - `tables[room_name][door_in][door_out]` &rightarrow; fewest steps, `inf` if impossible
    - `L, R, U, D = 0, 1, 2, 3`, so it's a dict of 4x4 lists
    - symmetric, 0 on the diagonal
  - the whole solution is building these tables for bigger and bigger versions of each room

- level 0: mundane rooms (`precompute_level_0`)
  - BFS inside the floor plan from each door, read off the distance to the other 3 doors
    - one BFS per **starting** door is enough (not one per pair), BFS reaches everything anyway
  - ex. `T`
    ```
    ##.##        L  R  U  D
    ##..#    L   0  6  8  4
    ..#..    R   6  0  4  4
    #...#    U   8  4  0  6
    ##.##    D   4  4  6  0
    ```
    - `L -> R`: `(2,0) (2,1) (3,1) (3,2) (3,3) (2,3) (2,4)` = 6
  - cost: 36 rooms x 4 BFS x 361 cells ≈ 52k cell visits, basically free

- level 1: rooms built out of rooms (`precompute_level_1_onwards`)
  - same question as level 0, just asked about a bigger room
    - "if I walk into this block through its `L` door, how far is its `R` door?"
  - the difference is what's inside
    ```
                   inside the room            pieces                 output
    level 0        19x19 floor plan           # and . cells          4x4 per room
    level 1        19x19 name grid            whole rooms (level 0)  4x4 per room
    ```
  - **which door is the block's `L`?**
    - a level 1 block has 19 openings on its left side (1 per room in column 0 of the name grid)
    - we **choose** the middle one: block `L` = the `L` door of the room at `(mid, 0)`
      - same for the other 3: `R` = room `(mid, n-1)`, `U` = room `(0, mid)`, `D` = room `(n-1, mid)`
    - the other openings get ignored, more on why that's ok further down
  - state: `(row, col, door)`
    - "I'm in the room at `(row, col)` of the name grid, standing on its `door`"
    - `(row, col)` is needed because the same room type shows up all over the grid, ex. in the example `T`'s grid
      ```
      92tt9
      2929t
      TTt2T     <- T at (2,0), (2,1), (2,4)
      ttt29
      99t9t
      ```
      - `T` at `(2,0)` going `R` lands in a `T`, `T` at `(2,1)` going `R` lands in a `t`, `T` at `(2,4)` going `R` leaves the block
      - same room type, same door, 3 different outcomes, so "I'm in a `T`" isn't enough
    - `door` is needed because crossing a room costs different amounts depending on how you came in (`T`: `L -> R` is 6, `L -> D` is 4)
    - the room type is still used, `grid[row][col]` is how you look up the crossing cost
  - two kinds of moves
    ```
    move                   from           to                   cost
    walk across a room     (r, c, A)      (r, c, B)            table[room][A][B]
    step through a door    (r, c, R)      (r, c+1, L)          1
    ```
    - walking across: same room, door changes
    - stepping through: room changes, door flips to the opposite one (leave through `R` &rightarrow; arrive through the neighbour's `L`)
      - not a quirk of the model, that's just how doors work, leaving through the top of a room means entering the room above through its bottom
      - put it all in one lookup so you never think about "opposite" again
        ```python
        STEP = {
            L: (0, -1, R),
            R: (0, +1, L),
            U: (-1, 0, D),
            D: (+1, 0, U),
        }
        ```
  - costs aren't all 1 anymore &rightarrow; **Dijkstra** (heap) instead of BFS
    - skip `inf` crossings (no point pushing a dead end)
    - mark visited on pop, skip stale entries
  - merged version (what I ended up writing)
    - do "walk across to door `B`, then step out through `B`" as one move
    - state now means "I just walked into this room through `door`"
    ```
    for exit_door in L, R, U, D:
        crossing = prev[room][door][exit_door]
        if crossing is inf: skip
        next cell = (row, col) moved in direction exit_door
        if next cell is in bounds:
            push (cost + crossing + 1, next cell, STEP[exit_door] arrive door)
        elif (row, col) == block_doors[exit_door]:
            record dists[start][exit_door] = cost + crossing      <- no +1, nothing to step into
    ```
  - **the finish line is stepping off the grid**
    - stepping off the grid = stepping out of the block
    - but only counts if it's through the **middle** door of that side, i.e. `(row, col) == block_doors[exit_door]`
      ```
      room      exit   off grid?   == block_doors[exit]?   result
      (2, 4)    R      yes         yes                     record block's R distance
      (0, 4)    R      yes         no (off-centre)         ignore
      (0, 4)    U      yes         no (U is (0, 2))        ignore
      (2, 3)    R      no          -                       push neighbour like normal
      ```
  - start state: `(mid, 0, L)` with cost 0 for the block's `L` door, i.e. you just walked into the middle-left room through its `L` door
  - ex. level 1 tables for the example
    ```
    T: [[0, 40, inf, inf], [40, 0, inf, inf], [inf, inf, 0, inf], [inf, inf, inf, 0]]
    t: [[0, inf, inf, 24], [inf, 0, 24, inf], [inf, 24, 0, inf], [24, inf, inf, 0]]
    9: all inf except 0 on the diagonal
    2: [[0, inf, 24, inf], [inf, 0, inf, 24], [24, inf, 0, inf], [inf, 24, inf, 0]]
    ```
    - `T`'s `L -> R = 40` is exactly the 40-step example from the puzzle
    - lots of `inf` is normal, at level 1 `T` only connects `L <-> R`, `t` only `L <-> D` and `R <-> U`, etc.

- going from level 1 to any level
  - this is the part that makes the whole thing work, and it took me a while to see
  - **you never need the expanded name grid**
  - the regrouping trick
    - what does `T` expanded **twice** look like?
      - take `T`'s name grid, replace every letter with its name grid, then replace every letter of **that** with its name grid
    - group it differently: do the inner replacements first
      - every letter in `T`'s **original** name grid turns into that room expanded once
      - i.e. `T` expanded twice = **`T`'s own 19x19 name grid, where every cell is a level 1 block**
    - and we already have a table for "every room, as a level 1 block" &rightarrow; that's `level1`
    - same thing one level up: `T` at level `k` = `T`'s own name grid where every cell is a level `k-1` block
      ```
      to compute     search over                      crossing costs come from
      level1[X]      X's 19x19 name grid              level0
      level2[X]      X's 19x19 name grid (same one)   level1
      level9[X]      X's 19x19 name grid (same one)   level8
      ```
    - **the grid never grows, only the numbers coming out of the previous table get bigger**
    - so `precompute_level_1_onwards(room, prev_tables)` is already the general function, call it in a loop feeding each level's tables into the next
      ```python
      prev = level0
      for _ in range(9):
          prev = {name: precompute_level_1_onwards(room, prev) for name, room in rooms.items()}
      answer = prev["T"][L][R]
      ```
  - why the moves are still correct at level `k`
    - "walk across a child" costs `prev[child][A][B]`: that's exactly what the previous table means, the distance between the middle doors of that child block
    - "step to the neighbouring child" still costs 1
      - a level `k-1` block's middle door is an **actual cell** on the edge of that block in the final map
      - neighbouring blocks are the same size, so their middle doors line up just like room doors do, 1 step apart
    - the block's own doors are the middle doors of its middle edge children, so the result is again "distance between this block's middle doors", same meaning as the input table &rightarrow; it can feed the next level
  - where is a level `k` block's middle door, in final-map cells?
    - width of a level `k` block: $W_k = n^{k+1}$ (level 0 = $n$, level 1 = $n^2$, ...)
    - the middle row of a block = middle child's offset + that child's middle row
    $$
    \frac{n - 1}{2} \cdot W_{k-1} + \frac{W_{k-1} - 1}{2} = \frac{n W_{k-1} - 1}{2} = \frac{W_k - 1}{2}
    $$
    - so it's the exact centre of the side at every level (needs `n` odd, which it is), "middle of the middle of the middle"
    - ex. example: level 0 row 2, level 1 row `2*5 + 2 = 12`, level 2 row `12*5 + 2 = 62`
      - row 12 is where the 40-step path in the puzzle starts and ends
  - **why level 9** (counting the layers)
    - level `k` = `k` layers of name grids sitting on top of the floor plans
    - 0 expansions is already 1 layer of names (`T`'s starting grid), each expansion adds a layer
    - so 8 expansions = 1 + 8 = **9 layers** &rightarrow; `level9`
    - sanity check with sizes: final width $n^{10} = n \cdot n^9$ (1 floor plan layer + 9 name layers)
      ```
      level   expansions   block width (example)   example T L->R
      1       0            25                      40
      2       1            125                     222
      3       2            625                     1168
      4       3            3125                    6006
      5       4            15625                   30520
      6       5            78125                   154062
      7       6            390625                  774688
      8       7            1953125                 3886566
      9       8            9765625                 19472200
      ```
    - in my code: `domain_expansion(rooms, 8)` loops `num_of_expansions + 1 = 9` times
    - the answer creeps towards ~2x the block width (1.6x at level 1, 1.99x at level 9), the path detours up and down through the rooms instead of going straight across

- the middle-door assumption
  - we only ever cross between two big blocks through their **middle** doors, the off-centre openings are ignored
    - in general the best path **could** cross somewhere off-centre, nothing in the text rules it out
  - why ignore them anyway
    - tracking every opening doesn't scale, a level `k` block has $n^k$ openings per side &rightarrow; billions by level 8, a table between every pair of them is impossible
    - ignoring openings can only make the answer **too big**, never too small
      - every path the method finds is a real path in the final map, it's just restricted
    - so the only question is whether it's ever too big
  - nothing is lost at the bottom level: inside a level 1 search every room's 4 doors are used, so you can cross between **any** two neighbouring rooms, only big-block-to-big-block crossings are restricted
  - checked against brute force (build the real map, multi-source BFS from every `.` on the left edge to any `.` on the right edge)
    ```
                     expansions   middle doors   brute force
    example          0            40             40
                     1            222            222
                     2            1168           1168
                     3            6006           6006
    input            0            1338           1338
                     1            40458          40458      (6859x6859 map, ~5s)
    ```
    - 2 expansions on the input is already 130321x130321, can't check further
  - so: an **assumption about the input**, not something I can prove, but it holds everywhere it can be tested
    - the [Tildes solution](https://tildes.net/~comp.advent_of_code/1xak/day_12_unfathomable_workshop) relies on the same thing ("very convenient" input)
    - same vibe as a lot of AoC puzzles, the input has hidden structure the text never promises

- bugs along the way
  - level 0 BFS checked the **current** cell instead of the neighbour
    - `grid[row][col] == "." and (row, col) not in visited` &rightarrow; the current cell is always already visited, so nothing ever got queued and every table was all `inf`
    - same for the "is this a door" check, needed `(nrow, ncol)`
  - level 0 diagonal stayed `inf`
    - the start door goes into `visited` right away, so it never gets a distance &rightarrow; set `dists[i][i] = 0` before the BFS
  - level 1 recorded the distance as soon as it **entered** the exit room
    - but you still have to walk across that last room
    - the numbers told you exactly what was missing
      ```
                 mine   expected   diff
      T L->R     34     40         6     <- T's L->R crossing
      t L->D     20     24         4     <- t's L->D crossing
      ```
  - level 1 only checked **where** I was, not **which door** I could get out of
    - `(row, col) in doors` &rightarrow; being in the bottom-middle room counted as reaching `D` even if that room can't take you to its `D` door
    - gave `T L->D = 22` instead of `inf`
    - both fixed by moving the finish check into the exit loop (the `elif` above): it adds the final crossing, and only fires for the right door
  - `(nrow, ncol) not in visited` on a set of 3-tuples is always true, harmless (the pop check does the real work) but dead code

- resources (`K` room types, `n` grid size, `E` expansions)
  - level 0: $K \cdot 4$ BFS's over $n^2$ cells &rightarrow; $O(K n^2)$
  - each level after: $K \cdot 4$ Dijkstras over $4 n^2$ states (each with up to 4 edges) &rightarrow; $O(K n^2 \log n)$ per level
  - total runtime: $O(E \cdot K \cdot n^2 \log n)$, ~0.76s on the input ($K = 36$, $n = 19$, 9 levels)
  - space: $O(K)$ for 2 levels of 4x4 tables + $O(n^2)$ for one Dijkstra at a time, ~17MB
  - vs brute force: $O(n^{2(E+2)})$ cells = $19^{20} \approx 3.8 \times 10^{25}$ for the input
