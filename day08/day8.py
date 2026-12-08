from math import ceil, sqrt

def find_password(seed, password_start, password_length):
    min_n = password_start + password_length 
    curr = list(seed)
    step = 1
    while len(curr) < min_n:
        start = step - 1
        copied = curr[start:start + step][::-1]
        curr.extend(copied)
        step += 1

    password_start -= 1
    return "".join(curr[password_start:password_start+password_length])

def find_char(seed, i):
    if i < len(seed):
        return seed[i]

    length = i + 1

    step = ceil((-1 + sqrt(1 + 8 * (length - len(seed)))) / 2)

    prev_length = len(seed) + step * (step - 1) // 2

    offset = i - prev_length
    source = 2 * step - 2 - offset

    return find_char(seed, source)

def find_password_optimized(seed, password_start, password_length):
    start = password_start - 1
    return "".join(
        find_char(seed, i)
        for i in range(start, start + password_length)
    )

# print("Part 1:", find_password("abcde", 60, 8))
print("Part 1: The password is", find_password("bdmwrvhq", 1514, 16))
print("Part 2: The password is", find_password_optimized("bdmwrvhq", 1514 + 100000000000000, 16))
