from pathlib import Path
from collections import defaultdict

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return lines

def cost_for_code(code):
    '''
    Returns the length of the shortest instruction string that can print `code`.

    Instruction j prints every position i with i % p == j. So a length p works
    when, within each group of positions sharing i % p, the known
    (non-'?') characters are all the same. Try p = 1, 2, ... and return the
    first that works. p = len(code) always works, since each group is then a
    single position.
    '''
    def test_p(p):
        idx_map = defaultdict(set)
        for i in range(len(code)):
            if code[i] == "?":
                continue
            idx_map[i % p].add(code[i])
            if len(idx_map[i % p]) > 1:
                # early exit
                return False 
            
        return True

    for p in range(1, len(code)):
        if test_p(p):
            return p
    return len(code)

def get_printing_cost(barcodes):
    return sum(cost_for_code(code) for code in barcodes)

def part1(input_path):
    lines = read_file(input_path)
    return get_printing_cost(lines)

def part2(input_path):
    lines = read_file(input_path)
    big_code = "".join(lines)
    return cost_for_code(big_code)

print(f"Part 1: The total number of required instruction is {part1("input.txt")}")
print(f"Part 2: The total number of required instruction is {part2("input.txt")}")