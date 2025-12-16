# rotl
def vine_whip(val, r_bits, max_bits = 32):
    return (val << r_bits | val >> max_bits - r_bits) & (1 << max_bits) - 1

# rotr
def leech_seed(val, r_bits, max_bits = 32):
    return (val >> r_bits | val << max_bits - r_bits) & (1 << max_bits) - 1

# 64 byte input --> gives you 16 numbers
nums = [
        1454433542,
        955021940,
        0xAB3A00ED,
        1399142311,
        0xAE54EA80,
        0xB4677DBC,
        1547421538,
        933541538,
        1051185089,
        0xA09C4E6E,
        0xA1AD9579,
        0xF92C9ACC,
        0xEB0668B8,
        1268979863,
        0x8CA53278,
        0x9F7AFFE5]
import string
charset = string.ascii_letters + string.digits + "{_}"

import random

random.seed(b'servine')
xor_nums = [random.getrandbits(32) for _ in range(16)]
multiply_nums = [random.getrandbits(32) for _ in range(0, 9)]
add_nums = [random.getrandbits(32) for _ in range(2, 14)]

# reverse shuffle
idxs = [i for i in range(len(nums))]
random.shuffle(idxs)

nums1 = [0] * len(nums)

for i, val in enumerate(idxs):
    nums1[val] = nums[i]

# rev add
for i in range(2, 14):
    nums1[i] = (nums1[i] - add_nums[i-2]) % 0x100000000

# rev mult
from z3 import *

original = [BitVec(f"x{i}", 32) for i in range(len(nums1))]
solver = Solver()

for i in range(9):
    solver.add((original[i] * multiply_nums[i] | 1) == nums1[i])

for i in range(9, 16):
    solver.add(original[i] == nums1[i])

solutions = []

while solver.check() == sat:
    model = solver.model()

    # Extract solution
    candidate = [model.eval(original[i]).as_long() for i in range(16)]

    # === reconstruct full input ===
    nums_tmp = candidate[:]

    # rev vine_whip
    for i in range(5, 16):
        nums_tmp[i] = leech_seed(nums_tmp[i], i)

    # rev xor
    for i in range(len(nums_tmp)):
        nums_tmp[i] ^= xor_nums[i]

    # convert to bytes
    data = b"".join(int.to_bytes(x, 4, "big") for x in nums_tmp)

    # strip zfill padding
    data = data.lstrip(b"\x00")

    # print only valid solutions
    try:
        s = data.decode()
        if s.startswith("blahaj{") and all([c in charset for c in s]):
            print("[+] Found valid solution:", s)
    except UnicodeDecodeError:
        pass

    # === block this model ===
    solver.add(
        Or(*[
            original[i] != model.eval(original[i])
            for i in range(16)
        ])
    )
