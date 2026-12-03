from pathlib import Path
from collections import Counter

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return lines

def count_squares(grid):
    m, n = len(grid), len(grid[0])
    max_length = min(m, n)
    squares = 0
    for row in range(m):
        for col in range(n):
                for length in range(1, min(max_length, n - col, m - row)):
                    if grid[row][col] == grid[row][col+length] == grid[row+length][col] == grid[row+length][col+length] == "#":
                        squares += 1
    return squares

def count_rotated_squares_unoptimized(grid): 
    '''
    From the examples, a square is defined as
    A = (r, c)
    B = (r+b,   c+a)
    C = (r+b+a, c+a-b)
    D = (r+a,   c-b)
    
    In part 1 a ranges from 1 -> max_length and b = 0. Same idea here but we range b as well (b range from 0 so we can get the upright square also)

    (the loops here are slightly wasteful, but better for understanding)
    '''
    m, n = len(grid), len(grid[0])
    size = max(m, n)
    def is_tree(r, c):
        return 0 <= r < m and 0 <= c < n and grid[r][c] == "#"

    squares = 0
    for row in range(m):
        for col in range(n):
            if grid[row][col] != "#":
                continue
            for a in range(1, size):
                for b in range(0, size):
                    if (is_tree(row + b,     col + a) and
                        is_tree(row + a + b, col + a - b) and
                        is_tree(row + a,     col - b)):
                        squares += 1
    return squares

def count_rotated_squares(grid):
    m, n = len(grid), len(grid[0])
    squares = 0
    for row in range(m):
        for col in range(n):
            if grid[row][col] != "#":
                continue
            for a in range(1, min(n - col, m - row)):
                for b in range(0, min(col, m - 1 - row - a) + 1):
                    if (grid[row + b][col + a] == "#" and
                        grid[row + a + b][col + a - b] == "#" and
                        grid[row + a][col - b] == "#"):
                        squares += 1
    return squares

def part1(input_path):
    grid = read_file(input_path)
    return count_squares(grid)

def part2(input_path):
    grid = read_file(input_path)
    return count_rotated_squares(grid)

print(f"The number of squares in part 1 is: {part1("input.txt")}")
print(f"The number of squares in part 2 is: {part2("input.txt")}")