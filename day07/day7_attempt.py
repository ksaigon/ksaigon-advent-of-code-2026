from pathlib import Path
from collections import defaultdict

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return lines

from dataclasses import dataclass

@dataclass
class At:
    id: str 
    row: int
    col: int
@dataclass
class From:
    id: str 
    drow: int 
    dcol: int 
    ref: str 
@dataclass
class Between:
    id: str 
    ref1: str 
    ref2: str

def process_command(cmd, values):
    if isinstance(cmd, At):
        values[cmd.id] = (cmd.row, cmd.col)
    elif isinstance(cmd, From):
        row, col = values[cmd.ref]
        values[cmd.id] = (row + cmd.drow, col + cmd.dcol)
    else:
        row1, col1 = values[cmd.ref1]
        row2, col2 = values[cmd.ref2]
        row = (row1 + row2) // 2 
        col = (col1 + col2) // 2
        values[cmd.id] = (row, col)
    return 

def build_graph(lines):
    graph = defaultdict(list)
    degrees = defaultdict(int)
    commands = {}
    
    for line in lines:
        if "from" in line:
            tokens = line.split(" ")
            id = tokens[0] 
            drow, dcol = tokens[2].split(",")
            ref = tokens[-1]
            from_ = From(id, int(drow), int(dcol), ref)
            commands[id] = from_
            graph[ref].append(id)
            degrees[id] += 1
        elif "between" in line:
            tokens = line.split(" ")
            id = tokens[0]
            ref1 = tokens[-3]
            ref2 = tokens[-1]
            between = Between(id, ref1, ref2)
            commands[id] = between
            graph[ref1].append(id)
            graph[ref2].append(id)
            degrees[id] += 2
        else:
            tokens = line.split(" ")
            id= tokens[0]
            row, col = tokens[-1].split(",")
            at = At(id, int(row), int(col))
            commands[id] = at 
    return graph, degrees, commands

def find_shovel(graph, degrees, commands, target):
    values = {}
    queue = [x for x in commands if degrees[x] == 0] # starting point
    for node in queue:
        process_command(commands[node], values)
        for neighbour in graph[node]:
            degrees[neighbour] -= 1
            if degrees[neighbour] == 0:
                queue.append(neighbour)    
    
    print(len(queue), len(graph))
    return values[target]


def part1(input_path):
    lines = read_file(input_path)
    graph, degrees, commands = build_graph(lines)
    return find_shovel(graph, degrees, commands, "SHOVEL")

def part2(input_path):
    lines = read_file(input_path)
    graph, degrees, commands = build_graph(lines)
    return find_shovel(graph, degrees, commands, "GDKSGJ")


# print(f"Part1: {part1("example.txt")}")
print(f"Part1: {part1("input.txt")}")
# print(f"Part2: {part2("example.txt")}")
print(f"Part2: {part2("input.txt")}")