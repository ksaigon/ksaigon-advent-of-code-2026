from pathlib import Path
from collections import Counter

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return lines

points = {
        "r": 0,
        "o": 1,
        "y": 2,
        "g": 3,
        "b": 4,
        "v": 5
    }

def calculate_steps(prev, curr):
    # Wraparound: you can map 0 to 6 in one expression by shifting down one, taking the mod, then shifting back up:
    steps = (points[curr] - points[prev] - 1) % 6 + 1
    return steps

def calculate_path_length(program):
    prev = "r"
    res = 0
    for char in program:
        steps = calculate_steps(prev, char)
        res += steps
        # print(f"{prev} -> {char}: {steps}")
        prev = char  
    
    return res 

# def go_far(program):
#     counter = Counter(program)
#     curr = "r"
#     res = 0
#     reconstructed = [curr]
#     while counter:
#         max_dist, max_dist_char = 0, ""
#         for char in counter:
#             steps = calculate_steps(curr, char)
#             if steps > max_dist:
#                 max_dist = steps
#                 max_dist_char = char
        
#         # print(f"curr: {curr}, next: {max_dist_char}, steps: {max_dist}")
#         res += max_dist
#         curr = max_dist_char 
#         reconstructed.append(curr)
#         counter[max_dist_char] -= 1
#         if not counter[max_dist_char]: 
#             del counter[max_dist_char]
    # return "".join(reconstructed), res

def go_far(program):
    # Greedy insight: same color is always distance 6 (the max), and taking it
    # leaves you on the same color, so the greedy uses up every instruction of the
    # current color before it moves on. After that, the best remaining move is the
    # nearest color behind you (5, then 4, ...). So the colors always get visited
    # in the order r, v, b, g, y, o, and rearranging is just count + sort.
    counts = Counter(program)
    rearranged = "".join(c * counts[c] for c in "rvbgyo")
    return rearranged, calculate_path_length(rearranged)

def part1(input_path):
    lines = read_file(input_path)
    for line in lines:
        steps = calculate_path_length(line)
        print(f"Part 1: total steps in program {line} is {steps}")

def part2(input_path):
    lines = read_file(input_path)
    for line in lines:
        reconstructed_program, steps = go_far(line)
        print(f"Part 2: program {line} is reconstructed to {reconstructed_program} which result in {steps} steps")

# part1("example.txt")
part1("input.txt")
# part2("example2.txt")
part2("input.txt")