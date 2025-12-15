#!/usr/bin/env python3
import struct

def transform(y, z, sum_val, key, index, sum_index):
    """
    Implements the transform function from IDA:
    - y: [ebp-4] (previous value)
    - z: [ebp-8] (next value)
    - sum_val: ebx (sum)
    - key: array at edi
    - index: [ebp-0Ch]
    - sum_index: [ebp-10h] = (sum >> 2) & 3
    """
    # ((y >> 5) ^ (z << 2)) + ((z >> 3) ^ (y << 4))
    part1 = ((y >> 5) ^ (z << 2)) + ((z >> 3) ^ (y << 4))
    
    # (sum ^ z) + (key[(index & 3) ^ sum_index] ^ y)
    key_index = (index & 3) ^ sum_index
    part2 = (sum_val ^ z) + (key[key_index] ^ y)
    
    # XOR the two parts
    result = part1 ^ part2
    
    # Ensure 32-bit unsigned
    return result & 0xFFFFFFFF

def encrypt(data, key):
    """
    Encrypts 16 bytes of data into 20 bytes using the custom XTEA variant
    data: list of 4 DWORDs (16 bytes)
    key: list of 4 DWORDs (16 bytes)
    Returns: list of 5 DWORDs (20 bytes)
    """
    # Make a copy and extend to 5 DWORDs
    v = data[:] + [0]
    
    rounds = 16
    delta = 0x9E3779B9
    sum_val = 0
    
    for _ in range(rounds):
        sum_val = (sum_val + delta) & 0xFFFFFFFF
        sum_index = (sum_val >> 2) & 3
        
        # Transform each element in the circular pattern
        # v[0] += transform(v[4], v[1], sum, key, 0, sum_index)
        v[0] = (v[0] + transform(v[4], v[1], sum_val, key, 0, sum_index)) & 0xFFFFFFFF
        
        # v[1] += transform(v[0], v[2], sum, key, 1, sum_index)
        v[1] = (v[1] + transform(v[0], v[2], sum_val, key, 1, sum_index)) & 0xFFFFFFFF
        
        # v[2] += transform(v[1], v[3], sum, key, 2, sum_index)
        v[2] = (v[2] + transform(v[1], v[3], sum_val, key, 2, sum_index)) & 0xFFFFFFFF
        
        # v[3] += transform(v[2], v[4], sum, key, 3, sum_index)
        v[3] = (v[3] + transform(v[2], v[4], sum_val, key, 3, sum_index)) & 0xFFFFFFFF
        
        # v[4] += transform(v[3], v[0], sum, key, 4, sum_index)
        v[4] = (v[4] + transform(v[3], v[0], sum_val, key, 4, sum_index)) & 0xFFFFFFFF
    
    return v

def decrypt(ciphertext, key):
    """
    Decrypts 20 bytes of ciphertext into 16 bytes using the custom XTEA variant
    ciphertext: list of 5 DWORDs (20 bytes)
    key: list of 4 DWORDs (16 bytes)
    Returns: list of 4 DWORDs (16 bytes)
    """
    v = ciphertext[:]
    
    rounds = 16
    delta = 0x9E3779B9
    sum_val = (delta * rounds) & 0xFFFFFFFF
    
    for _ in range(rounds):
        sum_index = (sum_val >> 2) & 3
        
        # Reverse the operations in reverse order
        # v[4] -= transform(v[3], v[0], sum, key, 4, sum_index)
        v[4] = (v[4] - transform(v[3], v[0], sum_val, key, 4, sum_index)) & 0xFFFFFFFF
        
        # v[3] -= transform(v[2], v[4], sum, key, 3, sum_index)
        v[3] = (v[3] - transform(v[2], v[4], sum_val, key, 3, sum_index)) & 0xFFFFFFFF
        
        # v[2] -= transform(v[1], v[3], sum, key, 2, sum_index)
        v[2] = (v[2] - transform(v[1], v[3], sum_val, key, 2, sum_index)) & 0xFFFFFFFF
        
        # v[1] -= transform(v[0], v[2], sum, key, 1, sum_index)
        v[1] = (v[1] - transform(v[0], v[2], sum_val, key, 1, sum_index)) & 0xFFFFFFFF
        
        # v[0] -= transform(v[4], v[1], sum, key, 0, sum_index)
        v[0] = (v[0] - transform(v[4], v[1], sum_val, key, 0, sum_index)) & 0xFFFFFFFF
        
        sum_val = (sum_val - delta) & 0xFFFFFFFF
    
    # Return only the first 4 DWORDs (16 bytes)
    return v[:4]

def main():
    # The ciphertext from the challenge
    ciphertext = [
        0xFD3D4259,
        0x77B94443,
        0x6A87DAFC,
        0xD5D7CAEC,
        0x93A7039C
    ]
    
    # The key: "whats_a_nice_key"
    key_bytes = b"sixteen_byte_key"
    key = list(struct.unpack("<4I", key_bytes))
    
    print("Ciphertext:", [hex(x) for x in ciphertext])
    print("Key:", key_bytes)
    print()
    
    # Decrypt
    plaintext = decrypt(ciphertext, key)
    
    print("Decrypted DWORDs:", [hex(x) for x in plaintext])
    
    # Convert to bytes
    plaintext_bytes = struct.pack("<4I", *plaintext)
    print("Decrypted bytes (hex):", plaintext_bytes.hex())
    print("Decrypted bytes (ASCII):", plaintext_bytes)
    
    # Verify by encrypting back
    print("\n--- Verification ---")
    encrypted = encrypt(plaintext, key)
    print("Re-encrypted:", [hex(x) for x in encrypted])
    print("Matches original:", encrypted == ciphertext)

if __name__ == "__main__":
    main()