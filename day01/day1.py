from pathlib import Path
from collections import Counter
from math import prod
import heapq

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return lines

def get_top_3(ids):
    counter = Counter(ids)
    top3 = counter.most_common(3)
    return prod([int(id_) for id_, count in top3])

def get_bottom_3(ids):
    counter = Counter(ids)
    bottom3 = heapq.nsmallest(3, counter.items(), key=lambda x: x[1])
    return prod([int(id_) for id_, count in bottom3])

def part1(input_path):
    lines = read_file(input_path)
    return get_top_3(lines)

def part2(input_path):
    lines = read_file(input_path)
    return get_bottom_3(lines)

print(f"The product of the top 3 most common ids are {part1("input.txt")}")
print(f"The product of the top 3 least common ids are {part2("input.txt")}")