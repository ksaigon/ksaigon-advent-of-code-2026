from pathlib import Path
from collections import defaultdict, deque
from math import sqrt

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return lines

def build_graph(lines):
    graph = defaultdict(list)
    degrees = defaultdict(int)
    for line in lines:
        u, neighbours = line.split("-")
        u = int(u)
        neighbours = neighbours.split(",")
        for v in neighbours:
            v = int(v)
            graph[u].append(v)
            graph[v].append(u)
            degrees[u] += 1
            degrees[v] += 1
    return graph, degrees

def find_center(lines):
    graph, degrees = build_graph(lines)
    # center is the same distance from all corners 
    corners = [x for x in degrees if degrees[x] == 2]

    n = int(sqrt(len(graph)))
    target = (n - 1)
    def bfs(start):
        queue = deque([start])
        visited = {start:0}
        res = set()
        dist = 1
        while queue:
            for _ in range(len(queue)):
                node = queue.popleft()
                if visited[node] == target:
                    res.add(node)
                for neighbour in graph[node]:
                    if neighbour not in visited:
                        visited[neighbour] = dist 
                        queue.append(neighbour)
            dist += 1
        return res 

    sets = [bfs(corner) for corner in corners]
    return set.intersection(*sets).pop()

def find_orientation(lines, coordinate_deltas, target):
    graph, degrees = build_graph(lines)
    # center is the same distance from all corners 
    corners = [x for x in degrees if degrees[x] == 2]
    print(corners)

    n = int(sqrt(len(graph)))
    def bfs(start):
        queue = deque([start])
        visited = {start:0}
        dist = 1
        while queue:
            for _ in range(len(queue)):
                node = queue.popleft()
                for neighbour in graph[node]:
                    if neighbour not in visited:
                        visited[neighbour] = dist 
                        queue.append(neighbour)
            dist += 1
        return visited 

    dist_from_corner_1 = bfs(corners[0])
    adjcent_corner = [x for x in corners if dist_from_corner_1[x] == n - 1][0]
    dist_from_corner_2 = bfs(adjcent_corner)

    coordinates = {}
    for node in dist_from_corner_1:
        # row + col = dist1
        # row + (n-1-col) = dist2 
        # 2row = dist1 + dist2 - (n - 1)
        dist1, dist2 = dist_from_corner_1[node], dist_from_corner_2[node]
        row = (dist1 + dist2 - n + 1) // 2
        col = dist1 - row 
        coordinates[node] = (row, col)

    orientations = [
        (0, False),
        (1, False),
        (2, False),
        (3, False),
        (0, True),
        (1, True),
        (2, True),
        (3, True),
    ]
    def transform(r, c, rotation, flipped):
        if flipped:
            c = -c
        for _ in range(rotation):
            r, c = c, -r
        return r, c

    # find orientation
    for rotation, flipped in orientations:
        deltas = set()
        for i in range(3):
            row, col = coordinates[i+1]
            row, col = transform(row, col, rotation, flipped)
            nrow, ncol = coordinate_deltas[i]
            drow, dcol = nrow - row, ncol - col 
            deltas.add((drow, dcol))
            if len(deltas) > 1: break 

        if len(deltas) == 1:
            # this is the correct orientation
            drow, dcol = list(deltas)[0]
            target_row, target_col = coordinates[target]
            target_row, target_col = transform(target_row, target_col, rotation, flipped)
            return target_row + drow, target_col + dcol

    return -1

def part1(input_path):
    lines = read_file(input_path)
    return find_center(lines)

def part2(input_path, coordinates, target):
    lines = read_file(input_path)
    return find_orientation(lines, coordinates, target)


print(f"Part1: {part1("input.txt")}")
print(f"Part2: {part2("input.txt", [(47,30),(29,59),(56,35)], 2026)}")