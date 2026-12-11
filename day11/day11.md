### Day 11: Sprawling Warehouse

- problem
  - first line is `init = 2026`, then a list of lines that each update `acc`
    - `acc = acc + X` &rightarrow; shift
    - `acc = X - acc` &rightarrow; flip
    - either one can end in `if acc < C` / `if acc > C`, if the check fails the line does nothing
  - think of the whole program as a function `f(acc)`
  - part 1: item number in, location ID out &rightarrow; `f(2026)`
  - part 2: turns out it's the other way, location ID in, item number out
    - count every starting value `x` (any integer, can be negative) with `f(x) == 2026`
    - example: exactly 40 of them, `412, 415, ..., 507`

- part 1: just run it (`run_program`)
  - `Instruction.calculate` does `self.op(self.X, acc)`, so `X + acc` or `X - acc`
    - the comment says the order "happens to work", it actually always does: `+` doesn't care about order, and the `-` lines are always written `X - acc`
  - ex. example: `f(2026) = 3545`

- part 2: what's being asked
  - same program, but now 2026 is the **output** you want, ignore the `init` line
  - tracing one of the 40 by hand, `412`:
    ```
       412 ->    460   acc = acc + 48 if acc < 460
       460 ->   1078   acc = 1538 - acc
      1078 ->   1031   acc = 2109 - acc if acc > 1055
      1031 ->   1544   acc = acc + 513
      1544 ->   1544   acc = acc + -8 if acc > 1554      (skipped)
      1544 ->   2393   acc = 3937 - acc
      2393 ->   2380   acc = 4773 - acc if acc > 2385
      2380 ->   2380   acc = acc + 1 if acc > 2380       (skipped)
      2380 ->   2385   acc = 4765 - acc if acc < 2382
      2385 ->   2385   acc = acc + -1 if acc < 2384      (skipped)
      2385 ->   2385   acc = 4769 - acc if acc < 2385    (skipped)
      2385 ->   2026   acc = acc + -359
    ```
  - brute force works on the example (try every `x` in a range, count the 2026's)
  - but the input's constants are ~$10^{13}$, can't try every integer

- solution: batches of states as intervals (`find_inputs`)
  - general idea
    - neighbouring numbers usually take the same branch at every `if`, so they move together
    - ex. `acc = acc + 48 if acc < 460`: every number from 460 to a trillion stays put, every number below gets +48 &rightarrow; 2 facts instead of a trillion runs
    - so track **batches of states**, written as intervals `[lo, hi]`, and only do math on the endpoints
    - start with one batch, `[-inf, inf]` (every possible location ID)
  - each line, go through every interval and build the list for the next line
    - split it into the part that passes the `if` and the part that fails
    - passing part gets the shift / flip, failing part is carried over unchanged
  - what the ops do to an interval
    - shift: `[lo, hi]` &rightarrow; `[lo + X, hi + X]`
    - flip: `X - acc` mirrors around `X / 2`, so it **reverses the order** and the ends swap: `[lo, hi]` &rightarrow; `[X - hi, X - lo]`
      - ex. `10 - acc` on `[2, 5]` &rightarrow; `[5, 8]`, the new low comes from the old high
  - the final list is the final state, count how many times 2026 shows up in it
    - works because inside a batch it's only ever shifts and flips, which never squash 2 numbers together and never leave gaps
    - so every value in a batch's final interval was hit by **exactly one** starting value from that batch
    - &rightarrow; answer = number of final intervals containing 2026
    - batches can overlap, that's fine, they're different starting values ending up in the same place (so don't merge them)

- splitting without a pile of cases (`Conditional.ranges` + `intersect`)
  - each conditional has a pass range and a fail range, both intervals
    ```
    condition     yes (passes)     no (fails)
    acc < C       [-inf, C - 1]    [C, inf]
    acc > C       [C + 1, inf]     [-inf, C]
    no if         [-inf, inf]      [inf, -inf]   <- empty
    ```
    - the "no if" fail range is written as a backwards interval instead of `None`, intersecting anything with it is always empty, so no special case in the loop
  - then for every interval it's always: `yes = interval ∩ yes_range`, `no = interval ∩ no_range`, drop whichever is empty
  - `intersect(a, b)`: bigger of the lows, smaller of the highs, empty if `lo > hi`
  - ex. `[0, 100]` with `acc < 460`
    - yes: `[max(0, -inf), min(100, 459)] = [0, 100]` &rightarrow; all of it gets the shift
    - no: `[max(0, 460), min(100, inf)] = [460, 100]` &rightarrow; empty, dropped
  - `ranges()` only depends on the line, so it's computed once per line, not once per interval

- bugs along the way
  - first version had explicit cases, and when the cutoff was outside the interval it always sent the whole interval to "fails"
    - wrong for half of those: `[0, 100]` with `acc < 460` is entirely **passing**
    - lesson: the cutoff being outside means there's no split, it doesn't tell you which side you're on
  - cutoff landing on an endpoint (ex. `acc < 5` on `[5, 10]`) made empty intervals like `[5, 4]` that got carried along forever
    - harmless for the count (an empty interval never contains 2026), but cluttered the debug prints
  - both went away with the intersection version

- first attempt: a plain list of intervals
  - correct on the example (40), but on the input it never finished
  - measured: the list grows ~10x every 10 lines
    ```
    line    intervals
    10      12
    40      2060
    60      91588
    73      2182478    <- stopped here
    ```
    - at that rate it'd be ~$10^{14}$ intervals by the end &rightarrow; OOM, not "let it run"
  - but almost all of them were **duplicates**
    - two different intervals can get cut down to the exact same piece
    - ex. example line 5, `acc = acc + -8 if acc > 1554`: both `[-inf, 1568]` and `[-inf, 1566]` have the same failing part, `[-inf, 1554]`
    - and identical intervals behave identically from then on, so there's no reason to track them separately

- solution: `Counter` of intervals
  - `intervals` maps `(lo, hi)` &rightarrow; how many copies of that interval there are
    - keys have to be tuples, lists aren't hashable (so `intersect` returns a tuple too)
  - each piece adds its parent's count (`+= count`, not `+= 1`), duplicates merge as soon as they're made
  - final answer: sum of the **counts** of the intervals containing 2026, not the number of intervals
  - ex. example's final state
    ```
    (2026, 2027): 10
    (2026, 2026): 18
    (2026, inf):   2
    (2026, 2029): 10
    (2028, 2029):  8    <- doesn't contain 2026
    ```
    `10 + 18 + 2 + 10 = 40`
  - measured on the input
    ```
    line    distinct    total (what the list version would hold)
    80      85          8423788
    120     123         20870269082
    160     36          94231255714856
    ```
    - peak 124 distinct intervals, whole input in ~0.04s and ~16MB

- resources (`L` lines, `K` distinct intervals at once):
  - runtime: $O(L \cdot K)$, each line touches every interval once and makes at most 2 pieces
    - without the counter `K` can double every line &rightarrow; $O(2^L)$ worst case
  - space: $O(K)$ for the counter
