from pathlib import Path

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return [list(line) for line in lines]

def read_solved_example(solved_path):
    # header line "<input file> <expected time>" followed by the solved grid
    ROOT = Path(__file__).resolve().parent
    with open(ROOT / solved_path, "r", encoding="utf-8") as f:
        header, *grid_lines = f.read().strip().splitlines()
    example_path, expected_time = header.split()
    return example_path, int(expected_time), [list(line) for line in grid_lines]

traces = {
    "|": {(-1,0), (1,0)},
    "-": {(0,-1), (0,1)},
    "F": {(1,0), (0,1)},
    "7": {(1,0), (0,-1)},
    "L": {(-1,0), (0,1)},
    "J": {(-1,0), (0,-1)}
}

traces_cost = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13
}

def find_possible_trace(row, col, grid):
    m, n = len(grid), len(grid[0])
    must, cant = set(), set()

    for drow, dcol in [[0,1],[0,-1],[1,0], [-1,0]]:
        nrow, ncol = row + drow, col + dcol
        if nrow < 0 or nrow >= m or ncol < 0 or ncol >= n or grid[nrow][ncol] == "#":
            cant.add((drow,dcol)) # add (drow, dcol) instead of (nrow, ncol) to make it easier to check later
        elif grid[nrow][ncol] == ".":
            continue
        else:
            # it's another trace, see if we have to connect 
            neighbour = grid[nrow][ncol]
            if (-drow, -dcol) in traces[neighbour]:
                must.add((drow,dcol))
            else:
                cant.add((drow,dcol))

    candidates = []
    for trace, trace_must in traces.items():
        if must.issubset(trace_must) and cant.isdisjoint(trace_must):
            candidates.append(trace)
    return candidates

def solve_grid(grid):
    m, n = len(grid), len(grid[0])
    unsolved = [[row, col] for col in range(n) for row in range(m) if grid[row][col] == "."]
    solved_cells = [] # (row, col, old_value)
    while unsolved:
        new_unsolved = []
        for row, col in unsolved:
            possible_traces = find_possible_trace(row, col, grid)
            if len(possible_traces) == 1:
                solved_cells.append((row,col, grid[row][col]))
                grid[row][col] = possible_traces[0]
                # print("solved", (row, col), grid[row][col])
            else:
                new_unsolved.append((row,col))

        if len(unsolved) == len(new_unsolved):
            # no new development
            break
        unsolved = new_unsolved
    return grid, solved_cells

def unsolve_grid(grid, changelog):
    for row, col, old_val in changelog:
        grid[row][col] = old_val
    return grid

def calculate_time(grid):
    m, n = len(grid), len(grid[0])
    total = 0
    for row in range(m):
        for col in range(n):
            if grid[row][col] in traces_cost:
                factor = 1 + row + (col * 1000)
                cost = traces_cost[grid[row][col]] * factor
                total += cost 
    return total

def is_closed(grid):
    m, n = len(grid), len(grid[0])
    non_hashtag = 0
    for srow in range(m-1,-1,-1):
        for scol in range(n-1,-1,-1):
            if grid[srow][scol] == ".":
                return False 
            if grid[srow][scol] != "#":
                prev_row, prev_col = -1, -1 # sentinel
                row, col = srow, scol
                start = (row, col)
                non_hashtag += 1

    visited = 0
    while True:
        for drow, dcol in traces[grid[row][col]]:
            nrow, ncol = row + drow, col + dcol
            if 0 <= nrow < m and 0 <= ncol < n and grid[nrow][ncol] != "#" and (nrow, ncol) != (prev_row, prev_col):
                prev_row, prev_col = row, col 
                row, col = nrow, ncol 
                break 
        visited += 1
        if (row, col) == start:
            break 

    return visited == non_hashtag

def try_to_close_system(grid):
    if is_closed(grid):
        return True
    
    m, n = len(grid), len(grid[0])
    for row in range(m):
        for col in range(n):
            if grid[row][col] == ".":
                candidates = find_possible_trace(row, col, grid)
                if not candidates:
                    return False 
                
                for trace in candidates:
                    old_val = grid[row][col] 
                    grid[row][col] = trace 
                    _, changelog = solve_grid(grid)
                    if try_to_close_system(grid): 
                        return True
                    else:
                        # undo 
                        unsolve_grid(grid, changelog)
                        grid[row][col] = old_val
                # here means that we can't get anything to work for this cell (row, col), means it's wrong
                return False

    return False 

def part1(input_path):
    grid = read_file(input_path)
    solved_grid, _ = solve_grid(grid)
    return calculate_time(solved_grid)

def part2(input_path):
    grid = read_file(input_path)
    solve_grid(grid)
    try_to_close_system(grid)
    return calculate_time(grid)

def compare(solved_grid, solution_grid):
    diffs = []
    m, n = len(solved_grid), len(solved_grid[0])
    for row in range(m):
        for col in range(n):
            if solved_grid[row][col] != solution_grid[row][col]:
                diffs.append(f"{(row,col)}: expected: {solution_grid[row][col]}, actual: {solved_grid[row][col]}")
    return diffs

def run_tests(part, solve):
    # solve takes a grid and returns the solved grid; checks it against every testdata/*_part_<part>_solved.txt
    ROOT = Path(__file__).resolve().parent
    for solved_path in sorted((ROOT / "testdata").glob(f"*_part_{part}_solved.txt")):
        input_path, expected_time, expected_grid = read_solved_example(solved_path)
        grid = solve(read_file(input_path))
        time = calculate_time(grid)
        diffs = compare(grid, expected_grid)
        print(f"{solved_path.name} ({input_path})")
        print("\tgrid ok" if not diffs else f"\tgrid MISMATCH: {diffs}")
        print("\tscore ok" if expected_time == time else f"\tscore MISMATCH: expected {expected_time} got {time}")

print("Part 1", part1("input.txt"))
print("Part 2", part2("input.txt"))

# run_tests(1, lambda grid: solve_grid(grid)[0])
# run_tests(2, lambda grid: (try_to_close_system(grid), grid)[1])


# temp_grid = read_file("example.txt")
# temp_solved, _ = solve_grid(temp_grid)
# print(find_possible_trace(0,0,temp_grid))
# temp_grid[0][0] = "F"
# print(find_possible_trace(0,2,temp_grid))
# temp_grid[0][2] = "7"
# print(find_possible_trace(0,1, temp_grid)) # this one requires placing
# temp_grid[0][1] = "-"
# print(find_possible_trace(1, 0, temp_grid))
        
# temp_grid = read_file("example.txt")
# try_to_close_system(temp_grid)
# for row in temp_grid: print("".join(row))

# temp = """F-7#F7
# L7|FJ|
# FJLJFJ
# L7F7L7
# FJ|L7|
# L-J#LJ""".splitlines()
# print(is_closed(temp))