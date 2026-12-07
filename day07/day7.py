from pathlib import Path
import numpy as np

def read_file(input_path):
    ROOT = Path(__file__).resolve().parent
    input_path = ROOT / input_path
    with open(input_path, "r", encoding="utf-8") as f: # read it as unescaped raw text
        lines = f.read().splitlines()
    return lines

def solve(lines, target):
    # every capitalized word is a location; give each one a column in the matrix
    names = sorted({word for line in lines for word in line.split() if word.isupper()})
    col = {name: i for i, name in enumerate(names)}

    # one equation per line:  A[i] . positions = b[i]   (b has an x and a y column)
    A = np.zeros((len(lines), len(names)))
    b = np.zeros((len(lines), 2))
    for i, line in enumerate(lines):
        words = line.split()
        if words[2] == "at":           # "P is at x,y"          ->  P = (x, y)
            P, _, _, xy = words
            x, y = xy.split(",")
            A[i, col[P]] += 1
            b[i] = [int(x), int(y)]
        elif words[2] == "between":    # "P is between Q and R" ->  2P - Q - R = 0
            P, _, _, Q, _, R = words
            A[i, col[P]] += 2
            A[i, col[Q]] -= 1
            A[i, col[R]] -= 1
        else:                          # "P is dx,dy from Q"    ->  P - Q = (dx, dy)
            P, _, dxdy, _, Q = words
            dx, dy = dxdy.split(",")
            A[i, col[P]] += 1
            A[i, col[Q]] -= 1
            b[i] = [int(dx), int(dy)]

    positions = np.linalg.lstsq(A, b)[0]
    x, y = positions[col[target]]
    return round(x), round(y)

print(f"Part 1: The coordinates for 'SHOVEL' is {solve(read_file('input.txt'), 'SHOVEL')}")
print(f"Part 2: The coordinates for 'X' is {solve(read_file('input.txt'), 'X')}")
