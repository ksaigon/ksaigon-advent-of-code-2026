### Day 8

- problem
  - start with a `seed` string, then grow it in steps
    - at step `s` (starting at 1), take the `s` characters starting at index `s - 1`, reverse them, and append them to the end
    - i.e. `curr.extend(curr[s - 1 : 2s - 1][::-1])`
  - the password is the `password_length` characters starting at (1-indexed) position `password_start`
  - part 1: `password_start = 1514`, part 2: `password_start = 1514 + 10^14`

- first attempt: simulate it (`find_password`)
  - just keep appending until the string is long enough, then slice
  - ex. `seed = "abcde"`
    ```
    step 0: abcde
    step 1: abcde a              copy [0:1] = a    -> a
    step 2: abcde a cb           copy [1:3] = bc   -> cb
    step 3: abcde a cb edc       copy [2:5] = cde  -> edc
    step 4: abcde a cb edc caed  copy [3:7] = deac -> caed
    ```
  - works for part 1, but part 2 needs a string with $10^{14}$ characters &rightarrow; ~100 TB of memory, not happening
  - resources (`P` = `password_start`):
    - runtime: $O(P)$
    - space: $O(P)$

- solution: trace each character backwards
  - key observation: **we never create new letters, every appended letter is a copy of an earlier one**
    - so for any index `i`, if we know **where it was copied from**, we can just follow that index instead
    - keep following until we land inside `seed`, then return `seed[i]`
    - we never need to know what the letters are along the way, only their indices
  - everything below is 0-indexed, so the password starts at `i = password_start - 1`

  - length after a step
    - let $n$ = `len(seed)`, and $L(s)$ = length of the string **after** step $s$
    - step $s$ appends $s$ characters, so
    $$
    L(s) = n + (1 + 2 + \ldots + s) = n + \frac{s(s+1)}{2}
    $$
    - and the length **before** step $s$ (call it `prev_length`) is
    $$
    L(s - 1) = n + \frac{s(s-1)}{2}
    $$

  - which step created index `i`?
    - index `i` exists once the string has at least $i + 1$ characters
    - so we want the **smallest** $s$ such that $L(s) \geq i + 1$
    - let $m = i + 1 - n$ (how many characters past the seed we need), then
    $$
    \begin{align*}
    n + \frac{s(s+1)}{2} &\geq i + 1 \\
    \frac{s(s+1)}{2} &\geq m \\
    s^2 + s - 2m &\geq 0
    \end{align*}
    $$
    - the positive root of $s^2 + s - 2m = 0$ (quadratic formula) is
    $$
    s = \frac{-1 + \sqrt{1 + 8m}}{2}
    $$
    - the parabola is increasing for $s > 0$, so everything at or past the root works &rightarrow; round **up** to get the first integer step
    $$
    s = \left\lceil \frac{-1 + \sqrt{1 + 8m}}{2} \right\rceil
    $$
    - ex. `seed = "abcde"` ($n = 5$)
      ```
      i    m    root    step
      49   45   9.00    9      L(9)  = 5 + 45 = 50, just enough
      50   46   9.10    10     L(9)  = 50 isn't enough, need step 10
      59   55   10.00   10     L(10) = 5 + 55 = 60, just enough
      ```

  - integer-only version (no float rounding issues)
    - $s(s+1)$ is an integer, so $\frac{s(s+1)}{2} \geq m$ is the same as $\frac{s(s+1)}{2} > m - 1$
    $$
    \begin{align*}
    s^2 + s - 2(m - 1) &> 0 \\
    4s^2 + 4s + 1 &> 8m - 7 \\
    (2s + 1)^2 &> 8m - 7
    \end{align*}
    $$
    - $2s + 1$ is an integer, so this holds exactly when $2s + 1 > \lfloor\sqrt{8m - 7}\rfloor$, i.e. $2s + 1 \geq \text{isqrt}(8m - 7) + 1$
    - smallest $s$ that satisfies this:
    $$
    s = \left\lceil \frac{\text{isqrt}(8m - 7)}{2} \right\rceil = \left\lfloor \frac{\text{isqrt}(8m - 7) + 1}{2} \right\rfloor
    $$
    - in python: `step = (1 + isqrt(8 * m - 7)) // 2`
    - for part 2 the float version happens to be fine ($8m \approx 2^{50}$, well within a double's precision), but `isqrt` is guaranteed correct for any size

  - where was index `i` copied from?
    - step $s$ copies indices $s - 1, s, \ldots, 2s - 2$ and writes them **reversed** into `prev_length`, ..., `prev_length + s - 1`
    - ex. step 3 with `seed = "abcde"`: `prev_length = 8`
      ```
      destination   offset   source
      8             0        4
      9             1        3
      10            2        2
      ```
    - so the first destination slot gets the last source index ($2s - 2$), and each slot after that goes back by 1
    - let `offset = i - prev_length`, then
    $$
    \text{source} = (2s - 2) - \text{offset}
    $$
    - ex. index 9 &rightarrow; `offset = 1`, `source = 2(3) - 2 - 1 = 3` &rightarrow; `seed[3] = "d"`, matches the table above
    - `source` is always strictly smaller than `i` (it's an index that already existed before step $s$), so the recursion always terminates

  - algorithm: `find_char(seed, i)`
    - base case: `i < len(seed)` &rightarrow; return `seed[i]`
    - recursive case
      - find `step` with the formula above
      - `prev_length = len(seed) + step * (step - 1) // 2`
      - `source = 2 * step - 2 - (i - prev_length)`
      - return `find_char(seed, source)`
    - then `find_password_optimized` just calls `find_char` for each of the `password_length` indices

  - why it's so fast
    - `i` is created around step $s \approx \sqrt{2i}$, and `source` is at most $2s - 2$, so each hop takes $i$ to roughly $2\sqrt{2i}$
    - square-rooting over and over shrinks huge numbers ridiculously fast, ex. the actual trace for the first character of part 2:
      ```
      100,000,000,001,513 -> 26,532,945 -> 13,601 -> 265 -> 40 -> 10 -> 1   (seed[1] = "d")
      ```
    - only 6 hops to go from $10^{14}$ to inside the seed
    - each hop roughly halves the number of digits ($i \to \sqrt{i}$), so the number of hops is $O(\log \log i)$

  - resources (`P` = `password_start`, `K` = `password_length`):
    - runtime: $O(K \log \log P)$
      - each hop is $O(1)$ (treating `isqrt` as constant time for 64-bit sized numbers)
    - space: $O(\log \log P)$ for the recursion stack
