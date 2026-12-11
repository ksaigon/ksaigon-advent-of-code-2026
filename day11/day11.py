from pathlib import Path
from collections import defaultdict, Counter
import operator

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return lines

operators = {
    "+": operator.add,
    "-": operator.sub
}
comparators = {
    "<": operator.lt, 
    ">": operator.gt
}

class Conditional:
    def __init__(self, comp, rhs):
        self.op = None
        if comp:
            self.op = comparators[comp]
        self.rhs = rhs

    def process(self, lhs):
        if not self.op:
            return True 
        return self.op(lhs, self.rhs)

    def ranges(self):
        """(yes_range, no_range): the values that pass and fail this conditional.
        An empty range is written as [inf, -inf], so intersecting with it is always empty."""
        INF = float('inf')
        if not self.op:
            return [-INF, INF], [INF, -INF]
        if self.op == operator.lt:
            return [-INF, self.rhs - 1], [self.rhs, INF]
        return [self.rhs + 1, INF], [-INF, self.rhs]

    def __repr__(self):
        return f"Conditional(op={self.op!r}, val={self.rhs!r})"


class Instruction:
    def __init__(self, op, X, conditional=None):
        self.op = operators[op]
        self.X = X
        self.conditional = conditional
        
    def calculate(self, initial_val):
        # order technically matters but it happens to work for part 1
        return self.op(self.X, initial_val)

    def process(self, initial_val):
        if self.conditional.process(initial_val):
            return self.calculate(initial_val)
        else: # do nothing 
            return initial_val

    def __repr__(self):
        return f"Instruction(op={self.op!r}, X={self.X!r}, conditional={self.conditional!r})"

def parse_instructions(lines):
    initial_value_txt = lines[0]
    initial_value = int(initial_value_txt.split(" = ")[1])

    statements = lines[1:]
    instructions = []
    for statement in statements:
        rhs = statement.split(" = ")[1]
        rhs_tokens = rhs.split(" ")
        if rhs_tokens[1] == "+":
            op = "+"
            X = int(rhs_tokens[2])
        else:
            op = "-"
            X = int(rhs_tokens[0])
        if len(rhs_tokens) > 3:
            comp, val = rhs_tokens[-2:]
            conditional = Conditional(comp, int(val))
        else: 
            conditional = Conditional(None, None) 

        instructions.append(Instruction(op, X, conditional))
        
    return initial_value, instructions 

def run_program(initial_val, instructions):
    acc = initial_val
    for instruction in instructions:
        acc = instruction.process(acc)
        # print(instruction, acc)
    return acc

def intersect(a, b):
    """Overlap of two intervals, or None if they don't overlap."""
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return (lo, hi) if lo <= hi else None

def find_inputs(instructions, target):
    # interval -> how many copies of it there are (identical intervals behave identically)
    intervals = Counter({(float('-inf'), float('inf')): 1})
    for instruction in instructions:
        yes_range, no_range = instruction.conditional.ranges()
        new_intervals = Counter()
        for interval, count in intervals.items():
            yes, no = intersect(interval, yes_range), intersect(interval, no_range)
            if no: # don't do any operation on them
                new_intervals[no] += count
            if yes:
                lo, hi = yes
                if instruction.op == operator.add:
                    new_intervals[(lo + instruction.X, hi + instruction.X)] += count
                else:
                    new_intervals[(instruction.X - hi, instruction.X - lo)] += count
        intervals = new_intervals
    res = 0
    for (lo, hi), count in intervals.items():
        if lo <= target <= hi:
            res += count

    return res

def part1(input_path):
    lines = read_file(input_path)
    initial_val, instructions = parse_instructions(lines)
    return run_program(initial_val, instructions)

def part2(input_path):
    lines = read_file(input_path)
    target, instructions = parse_instructions(lines)
    return find_inputs(instructions, target)

# print("Part 1", part1("example.txt"))
print("Part 1: The location ID is", part1("input.txt"))

# print("Part 2", part2("example.txt"))
print("Part 2: The number of location IDs that produce number item is", part2("input.txt"))