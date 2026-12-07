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
    ordering = [x for x in range(len(graph)) if degrees[x] < 4] # less than 4 degrees mean it's on the borders
    for node in ordering:
        for neighbour in graph[node]:
            degrees[neighbour] -= 1
            if degrees[neighbour] == 3:
                ordering.append(neighbour)

    # the last processed node is the center
    return ordering[-1]

# note quite right
def find_new_coordinates(lines, new_coordinates, target):
    graph, degrees = build_graph(lines)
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

    dist = bfs(target)
    d1, d2, d3 = dist[1], dist[2], dist[3]
    (x1, y1), (x2, y2), (x3, y3) = new_coordinates

    matches = []
    for dx in range(-d1, d1 + 1):          # every sideways amount
        rest = d1 - abs(dx)                # steps left over for vertical
        for dy in {rest, -rest}:           # set: when rest == 0, don't add the same spot twice
            x, y = x1 + dx, y1 + dy        # a candidate spot for the target
            if abs(x - x2) + abs(y - y2) == d2 and abs(x - x3) + abs(y - y3) == d3:
                matches.append((x, y))
    return matches

def part1(input_path):
    lines = read_file(input_path)
    return find_center(lines)

def part2(input_path, new_coordinates, target):
    lines = read_file(input_path)
    return find_new_coordinates(lines, new_coordinates, target)

print(f"Part 1: The ID of the light in the middle of the grid is {part1("input.txt")}")
print(f"Part 2: The new coordinates of light ID 2026 is {part2("input.txt", [(47,30),(29,59),(56,35)], 2026)}")

