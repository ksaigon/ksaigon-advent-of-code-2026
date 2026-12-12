from pathlib import Path
import re
from collections import deque
import heapq

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().split("\n\n\n")
    return lines

class Room:
    def __init__(self, name, recursive, mundane):
        self.name = name
        self.recursive = recursive
        self.mundane = mundane

def parse_rooms(lines):
    rooms = {}
    for room_txt in lines:
        sections = room_txt.split("\n\n")
        name = re.search(r'"(.*?)"', sections[0]).group(1)
        recursive = [list(line) for line in sections[1].splitlines()]
        mundane = [list(line) for line in sections[2].splitlines()]
        room = Room(name, recursive, mundane)
        rooms[name] = room 
    return rooms

L, R, U, D = 0, 1, 2, 3
DIR_LABELS = ["L", "R", "U", "D"]
STEP = {
    L: (0, -1, R),
    R: (0, +1, L),
    U: (-1, 0, D),
    D: (+1, 0, U),
}

def find_doors(grid):
    m, n = len(grid), len(grid[0])
    doors = [None] * 4
    for row in range(m):
        for col in range(n):
            if grid[row][col] == ".":
                if col == 0:
                    doors[L] = (row, col)
                elif col == n - 1:
                    doors[R] = (row, col)
                elif row == 0:
                    doors[U] = (row, col)
                elif row == m-1:
                    doors[D] = (row, col)
    return doors

def precompute_level_0(room):
    grid = room.mundane
    m, n = len(grid), len(grid[0])
    dists = [[float('inf')] * 4 for _ in range(4)]
    doors = find_doors(grid)

    def bfs(start, start_idx):
        queue = deque([start])
        visited = {start}
        dists[start_idx][start_idx] = 0

        steps = 0
        while queue:
            for _ in range(len(queue)):
                row, col = queue.popleft()
                for nrow, ncol in [[row-1,col], [row+1,col], [row, col-1], [row,col+1]]:
                    if 0 <= nrow < m and 0 <= ncol < n and grid[nrow][ncol] == "." and (nrow, ncol) not in visited:
                        visited.add((nrow, ncol))
                        queue.append((nrow,ncol))
                        if (nrow, ncol) in doors:
                            door_idx = doors.index((nrow,ncol))
                            dists[start_idx][door_idx] = steps + 1
            steps += 1

    for i, door in enumerate(doors):
        bfs(door, i)

    # print(dists)
    return dists

def precompute_level_1_onwards(room, prev_level_dists):
    grid = room.recursive
    m, n = len(grid), len(grid[0])
    dists = [[float('inf')] * 4 for _ in range(4)]
    doors = [
        (m // 2, 0),    # left door 
        (m // 2, n-1),  # right door
        (0, n // 2),     # upper door
        (m-1, n // 2)   # lower door
    ]

    def dijkstra(start, start_idx):
        start_state = (0, start[0], start[1], start_idx)
        heap = [start_state]
        visited = set()
        dists[start_idx][start_idx] = 0
        while heap:
            cost, row, col, door = heapq.heappop(heap)
            if (row, col, door) in visited:
                continue 
            visited.add((row, col, door))
            
            room_name = grid[row][col]
            for exit_door, (drow, dcol, next_door) in STEP.items():
                nrow, ncol = row + drow, col + dcol
                crossing_cost = prev_level_dists[room_name][door][exit_door]
                if crossing_cost == float('inf'): 
                    continue 

                if 0 <= nrow < m and 0 <= ncol < n:
                    step_cost = 1
                    heapq.heappush(heap, (cost + crossing_cost + step_cost, nrow, ncol, next_door))
                elif (row, col) == doors[exit_door]:
                    # just go across to fully exit the block
                    dists[start_idx][exit_door] = min(dists[start_idx][exit_door], cost + crossing_cost)

    for i, door in enumerate(doors):
        dijkstra(door, i)
    return dists 
    
def domain_expansion(rooms, num_of_expansions):
    dists0 = {}
    for room in rooms.values():
        dists0[room.name] = precompute_level_0(room)

    prev_dists = dists0
    for _ in range(num_of_expansions+1):
        dists = {}
        for room in rooms.values():
            dists[room.name] = precompute_level_1_onwards(room, prev_dists)
        prev_dists = dists 
    return prev_dists

def part1(input_path):
    lines = read_file(input_path)
    rooms = parse_rooms(lines)
    final_expanded_dists = domain_expansion(rooms, 8)
    return final_expanded_dists["T"][L][R]
    

# print("Part 1:", part1("example.txt"))
print("Part 1:", part1("input.txt"))