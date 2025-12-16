# Source Generated with Decompyle++
# File: main.cpython-312.pyc (Python 3.12)

attack = input('What attack shall Servine use? > ')
print(f'''Servine used {attack}!''')

def vine_whip(val, r_bits, max_bits = 32):
    return (val << r_bits | val >> max_bits - r_bits) & (1 << max_bits) - 1


def leech_seed(val, r_bits, max_bits = 32):
    return (val >> r_bits | val << max_bits - r_bits) & (1 << max_bits) - 1


def bullet_seed(val):
    val = val.encode().zfill(64)
    nums = []
    for i in range(0, len(val), 4):
        nums.append(int.from_bytes(val[i:i + 4]))
    import random
    random.seed(b'servine')
    for i in range(len(nums)):
        nums[i] = nums[i] ^ random.getrandbits(32)
    for i in range(5, 16):
        nums[i] = vine_whip(nums[i], i)
    for i in range(0, 9):
        nums[i] = (nums[i] * random.getrandbits(32) | 1) % 0x100000000
    for i in range(2, 14):
        nums[i] = (nums[i] + random.getrandbits(32)) % 0x100000000
    random.shuffle(nums)
    if nums == [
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
        0x9F7AFFE5]:
        print("Servine's attack was very effective!")
        return None
    print("The attack wasn't very effective...")

bullet_seed(attack)
