from pathlib import Path
from collections import deque

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return lines

def process_cmd(curr, cmd):
    # extracted so it can be reused 
    if "*" in cmd:
        A = int(cmd[1:])
        curr *= A
    elif "/" in cmd:
        A = int(cmd[1:])
        curr = curr // A 
    elif "->" in cmd:
        A, B = cmd.split("->")
        curr = int(str(curr).replace(A, B))
    elif cmd == "oct":
        curr = int(format(curr, "o"))
    elif cmd == "bksp":
        curr = curr // 10 
    else:
        curr = int(str(curr) + cmd)
    return curr

# def sum_of_at_most_three_commands(buttons):
#     '''
#     Idea is to create all possible unqiue ordering of at most 3 presses, then processing them,
#     keeping track of the unique resulting number. Not the most efficient
#     '''
#     def process_button_sequence(sequence):
#         curr = 0
#         for cmd in sequence:
#             curr = process_cmd(curr, cmd)
#         return curr
    
#     button_set = set(buttons)
#     possible_numbers = set()
#     for k in range(1, 4):
#         for button_sequence in product(button_set, repeat=k):
#             possible_numbers.add(process_button_sequence(button_sequence))
#     return sum(possible_numbers)

def sum_of_at_most_three_commands(buttons):
    '''
    Start from 0, at each "node"/number, try an button. If that resulting number
    is not yet explore, add it onto the BFS. Track for depth as well.
    '''
    queue = deque([(0, 0)])
    seen = {0}
    while queue:
        num, depth = queue.popleft()
        if depth == 3:
            # can't click any more numbers
            continue 

        for button in buttons: 
            next_num = process_cmd(num, button)
            if  next_num not in seen:
                seen.add(next_num)
                queue.append((next_num, depth + 1))
    return sum(seen)

def sum_of_all_commands(buttons):
    '''
    Same as above but track for size of next number instead of depth
    '''
    queue = deque([0])
    seen = {0}
    while queue:
        num = queue.popleft()
        for button in buttons: 
            next_num = process_cmd(num, button)
            if len(str(next_num)) <= 4 and next_num not in seen:
                seen.add(next_num)
                queue.append(next_num)
            
    return sum(seen)

def part1(input_path):
    buttons = [x[1:-1] for x in read_file(input_path)[0].split(" ")]
    return sum_of_at_most_three_commands(buttons)

def part2(input_path):
    buttons = [x[1:-1] for x in read_file(input_path)[0].split(" ")]
    return sum_of_all_commands(buttons)


# print(f"Part1: {part1("example.txt")}")
print(f"Part 1: The sum of every number reachable in at most three button presses is {part1("input.txt")}")
# print(f"Part2: {part2("example.txt")}")
print(f"Part 2: The sum of every number reachable in any number of button presses is {part2("input.txt")}")