from pathlib import Path
from collections import deque, defaultdict
from itertools import permutations
from math import prod
from functools import cache 

def process_input(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        input_txt = f.read()
        regions_txt = input_txt.split("\n\n")
        regions = [
            [list(line) for line in region_txt.splitlines()] for region_txt in regions_txt
        ]
    return regions

def find_sources_and_destinations(region):
    m, n = len(region), len(region[0])
    srcs, dests = {}, {}
    for row in range(m):
        for col in range(n):
            if region[row][col] == "@":
                srcs[(row,col)] = len(srcs)
            elif region[row][col] == "S":
                dests[(row,col)] = len(dests)
    return srcs, dests 

def find_min_cost(graph):
    n = len(graph)
    @cache
    def dfs(i, bitmask):
        if i == n: 
            return 0 
        
        best = float('inf')
        for dest, cost in graph[i]:
            if not (bitmask >> dest) & 1:
                best = min(
                    best,
                    cost + dfs(i + 1, bitmask | (1 << dest))
                )
        return best 

    return dfs(0, 0)

def calculate_time_to_safety(region): # for just 1 region
    m, n = len(region), len(region[0])
    srcs, dests = find_sources_and_destinations(region)
    
    costs_graph = defaultdict(list)
    def bfs(start):
        queue = deque([start])
        visited = {start}
        start_id = srcs[start]
        dist = 0
        while queue:
            for _ in range(len(queue)):
                row, col = queue.popleft()
                if (row, col) in dests:
                    dest_id = dests[(row,col)]
                    costs_graph[start_id].append((dest_id, dist))
                for nrow, ncol in [[row-1,col],[row+1,col],[row,col-1],[row,col+1]]:
                    if 0 <= nrow < m and 0 <= ncol < n and region[nrow][ncol] != "#" and (nrow,ncol) not in visited:
                        visited.add((nrow,ncol))
                        queue.append((nrow,ncol))
            dist += 1

    for src in srcs:
        bfs(src)

    best_cost = find_min_cost(costs_graph)
    return best_cost

def find_shortest_path_broadcast_mode(region):
    m, n = len(region), len(region[0])
    srcs, dests = find_sources_and_destinations(region)
    start_state = tuple(srcs.keys())
    queue = deque([start_state])
    visited = {start_state}
    moves = 0 

    # note: we don't have to worry about overlap/2 robots being in the same cell
    while queue:
        print(moves, len(queue))
        for _ in range(len(queue)):
            positions = queue.popleft()
            # print(positions)
            if all(cell in dests for cell in positions):
                return moves 

            for drow, dcol in [[0,1],[0,-1],[1,0],[-1,0]]:
                new_positions = []
                for row, col in positions:
                    nrow, ncol = row + drow, col + dcol 
                    if 0 <= nrow < m and 0 <= ncol < n and region[nrow][ncol] != "#":
                        new_positions.append((nrow,ncol))
                    else:
                        # robot doesn't move
                        new_positions.append((row,col))
                new_positions = tuple(new_positions)
                if new_positions not in visited:
                    visited.add(new_positions)
                    queue.append(new_positions)
        moves += 1
    return moves

def part1(input_path):
    regions = process_input(input_path)
    # for region in regions:
    #     print("time:", calculate_time_to_safety(region))
    return prod([calculate_time_to_safety(region) for region in regions])

def part2(input_path):
    regions = process_input(input_path)
    for region in regions:
        print("time:", find_shortest_path_broadcast_mode(region))
    return prod([calculate_time_to_safety(region) for region in regions])

# print("Part 1:", part1("example.txt"))
# print("Part 1:", part1("input.txt"))

# print("Part 2:", part2("example.txt"))
# print("Part 2:", part2("input.txt"))

# regions = process_input("example.txt")
# calculate_time_to_safety(regions[0])
# calculate_time_to_safety(regions[1])
# calculate_time_to_safety(regions[2])

# regions = process_input("input.txt")
# calculate_time_to_safety(regions[1])

# regions = process_input("example.txt")
# find_shortest_path_broadcast_mode(regions[0])

regions = process_input("input.txt")
find_shortest_path_broadcast_mode(regions[1])

# regions = process_input("example.txt")
# calculate_time_to_safety(regions[0])
# calculate_time_to_safety(regions[1])
# calculate_time_to_safety(regions[2])

# regions = process_input("input.txt")
# calculate_time_to_safety(regions[1])

# regions = process_input("example.txt")
# print(find_shortest_path_broadcast_mode(regions[0]))

# regions = process_input("input.txt")
# print(find_shortest_path_broadcast_mode(regions[1]))

