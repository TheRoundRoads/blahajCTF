from pwn import *

'''
Identify start function and end function.

For each function do a dfs approach until the end function is reached

For the graph, it will be (node: [(neighbor, dirn, points), ...])
'''

GRAPH = {}
DEST = -1
TARGET = -1

def get_func_num(line):
    func_num = line.split("_")[1].split("(")[0]
    return int(func_num)

def parse_func(code, start_idx):
    # get function num
    global TARGET, GRAPH, DEST

    func_num = get_func_num(code[start_idx])

    # check if it is the end
    if "if w" in code[start_idx + 1]:
        # get target value
        TARGET = int(code[start_idx + 1].split("== ")[1][:-1])
        DEST = func_num
        return


    GRAPH[func_num] = []
    idx = start_idx
    while idx < len(code):
        line = code[idx]
        # end
        if "seriously" in line:
            return
        # check if
        if "if d" in line:
            dirn = line[-3]
            neighbor = get_func_num(code[idx + 1])
            val = int(code[idx+1].split("+ ")[1][:-1])
            GRAPH[func_num].append((neighbor, dirn, val))
            idx += 2
        else:
            idx += 1

def parse(code):
    idx = 0
    while idx < len(code):
        if "def main()" in code[idx]:
            break

        if "def funtime" in code[idx]:
            parse_func(code, idx)

        idx += 1

    return get_func_num(code[idx + 2])

def dfs(cur, dest, points, path):
    # base case
    if cur == dest:
        if points == 0:
            return path
        return ""

    if points < 0:
        return ""

    for neighbor, dirn, val in GRAPH[cur]:
        result = dfs(neighbor, dest, points - val, path + dirn)
        if result != "":
            return result

    return ""


def main():
    p = remote("misc-rescripter.chals.blahaj.sg", 28447)
    contents = p.recvuntil(b"You have 5 seconds").decode().split("\n")
    start = parse(contents)

    path = dfs(start, DEST, TARGET, "")
    p.sendlineafter(b"shimmy shimmy ya:", path.encode())
    print(p.recv())
    p.interactive()

# contents = open("out1.txt", "r").read().split("\n")
main()