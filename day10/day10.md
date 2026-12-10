### Day 10: Icy Expanse

- problem
  - each region is a grid of paths (`.`), crystals (`#`), robots (`@`) and shelters (`S`)
  - an instruction is `U`, `D`, `L` or `R`, and the answer is the product of the min instructions per region
  - part 1: each instruction goes to **one** robot, get every robot into its own shelter
  - part 2: broadcast mode, each instruction goes to **every** robot at once
    - a robot that would walk into a wall just stays put
    - robots can sit in a shelter and wait, but they still follow instructions, so they can walk back out

- clarifying the rules
  - robots can walk over a shelter to get to another one, a shelter is just a tile you're allowed to stand on
  - "two robots may not simultaneously occupy the same path" &rightarrow; *path* means the `.` tile, not the route
    - so two robots can take the exact same route, they just can't be on the same tile at the same moment
  - part 1 moves one robot one step at a time, and the answer counts instructions, not time
    - so interleaving robots doesn't save anything, "send one robot all the way, then the next" is fine
    - the only thing that could matter is **blocking**: a parked robot or a robot still at its start sitting on someone else's route
  - checked the example + input: blocking never happens
    - every robot is walled off in its own section, with exactly 1 shelter in it
    - so robots can never touch each other, which also answers part 2's "what if 2 robots move onto the same tile" (it can't happen, the puzzle never defines it)

- part 1: BFS + min cost matching (`calculate_time_to_safety`)
  - BFS from each robot to get its distance to every shelter it can reach
    - `costs_graph[robot_id] = [(shelter_id, dist), ...]`
  - then pick a 1:1 robot &rightarrow; shelter assignment with the smallest total (`find_min_cost`)
    - state: `(i, bitmask)` = "assigning robot `i`, shelters in `bitmask` are taken"
    - base case: `i == n` &rightarrow; everyone's assigned, return 0
    - recursive case: try every free shelter, `cost + dfs(i + 1, bitmask | (1 << dest))`, take the min
    - cached with `@cache`
  - note: since each robot can only reach 1 shelter, the assignment is actually forced here
    - the DP is the general version, it'd still work if robots shared a section
  - ex. first example region: `8 + 8 + 12 = 28`
  - resources (`R` robots, `S` shelters, `N` cells):
    - runtime: $O(R \cdot N)$ for the BFS's, $O(R \cdot 2^S \cdot S)$ worst case for the DP (states $\times$ choices)
    - space: $O(N)$ per BFS, $O(R \cdot 2^S)$ for the cache

- part 2: the state is **every robot at once**
  - one instruction moves everyone, so you can't think about robots one at a time anymore
  - state = tuple of all the robot positions, ex. `((1,1), (1,7), (1,13))`
  - from any state there are only 4 next states (`U/D/L/R`)
    - for each robot: next tile is a wall &rightarrow; stay, otherwise move
  - goal: every position is a shelter (`all(cell in dests for cell in positions)`)
    - don't need to check "own shelter" since a robot can only ever reach the 1 shelter in its section
  - walls are what make this work: they're how robots that start in different places line up
    - ex. first example, `RRRR`: the left robot is stuck against a `#` the whole time while the other 2 slide over
  - every instruction costs 1 and we want the shortest sequence &rightarrow; BFS, not backtracking
    - backtracking would explore the same sequences over and over with no shortest-first guarantee

- first attempt: plain BFS over the states (`find_shortest_path_broadcast_mode`)
  - bug: checked `visited` but never added to it
    - so the same states kept getting re-queued, frontier grew ~4x per level
      ```
      moves   frontier
      1       2
      4       75
      8       15399
      12      3550355
      ```
  - after fixing that it's correct on the example (21, 16, 34), but hangs on the input
  - why: the state space is $(\text{tiles per robot})^{\text{robots}}$
    - input region 1 has 12 robots, each in a 17 tile section &rightarrow; up to $17^{12} \approx 5.8 \times 10^{14}$ states
    - not all of those are reachable, but measured: the frontier **doubles every move**
      ```
      moves   frontier    visited     memory
      14      69668       132276      144MB
      16      290847      566619      569MB
      18      1127287     2271864     2.2GB
      ```
    - ~1KB per state (a tuple of 12 tuples), and nowhere near a goal yet &rightarrow; this is an OOM, not a let it run

- solution: A\*
  - general idea
    - BFS explores in order of **moves so far**, so it expands every state at 10 moves before any at 11
      - including obviously hopeless ones, ex. some robot wandered to the far end of its section
    - A\* adds `h(state)`, a quick guess of how many moves are **still** needed
    - and explores in order of `moves + h(state)` (the estimated total length through that state)
    - ex.
      - state A: 10 moves in, one robot is 30 tiles from a shelter &rightarrow; at least `10 + 30 = 40`
      - state B: 12 moves in, every robot within 5 tiles &rightarrow; at least `12 + 5 = 17`
      - BFS expands A first (fewer moves), A\* expands B first and might never touch A
  - the heuristic: `h = max over robots of (distance to nearest shelter)`
    - **must never overestimate**: one instruction moves each robot at most 1 tile, so the farthest robot needs at least that many instructions
    - as long as that holds, the first goal state popped off the heap is the minimum
  - precomputing `h` (`calc_dist_from_shelters`)
    - don't BFS per state, flip it: BFS **from all shelters at once** (all `S` in the starting queue with distance 0)
    - gives `dist[cell]` for every open tile, then `h` is just lookups: `max(dist[cell] for cell in state)`
    - works because a tile's distance to a shelter never depends on where the other robots are
    - one BFS for the whole region is fine: sections are walled off, so a tile's nearest shelter is always in its own section
  - the heap
    - push `(moves + h, moves, positions)`
    - sorts by `moves + h`
      - by `moves` alone &rightarrow; plain BFS again
      - by `h` alone &rightarrow; greedy best-first, finds *a* solution fast but not necessarily the shortest
    - `moves` is in the tuple so you know the real cost after popping (and it breaks ties)
    - mark `visited` on **pop**, not push: the same state can be pushed more than once, the first pop is the cheapest
      - safe here because `h` only changes by at most 1 per move
  - result: whole input in ~2.5s, the worst region ~1s, on the order of 100k states instead of millions and growing

- bug: answer was too high
  - `part2` printed the broadcast results per region, but returned `prod([calculate_time_to_safety(...)])` &rightarrow; that's the part 1 answer
  - broadcast needs fewer instructions than part 1 (`21 < 28`, `16 < 36`, `34 < 48`), so the part 1 answer is always too high
  - the example looked right because the printed per-region values were right, only the returned product was wrong

- other optimizations (not needed for my input)
  - store each tile as an int id instead of a `(row, col)` tuple &rightarrow; states take several times less memory
  - stronger heuristic: exact distance for **pairs** of robots (BFS over each pair's combined positions, $17^2 = 289$ states)
    - expanded ~30x fewer states, but the setup cost more than it saved on the region with 2 big sections

- resources (`R` robots, `N` cells, `V` states visited):
  - runtime: $O(N)$ for the shelter BFS, then $O(V \log V \cdot R)$ for the search (heap ops + building each `R`-length tuple)
    - worst case `V` is the full product of section sizes, the heuristic is what keeps it small in practice
  - space: $O(V \cdot R)$ for the visited set + heap
