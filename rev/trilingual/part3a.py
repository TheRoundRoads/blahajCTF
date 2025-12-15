def check_djb2(s, target_hex):
    # Initial hash value: 5381 (0x1505)
    h = 5381
    
    for char in s:
        # hash = hash * 33 + char
        # In python we mask to 32-bit to simulate the BX:AX registers
        h = (h * 33 + char) & 0xFFFFFFFF
    
    return h == target_hex

def solve_chunks():
    charset = range(32, 127) # Printable ASCII

    print("--- Solving Chunk 1 ---")
    # Constraint: b1 ^ b2 == 6
    # Target Hash: 0x7C9A7F23
    for b0 in charset:
        for b1 in charset:
            # Apply XOR constraint to find b2 immediately
            b2 = b1 ^ 6
            if not (32 <= b2 <= 126): continue
            
            for b3 in charset:
                candidate = [b0, b1, b2, b3]
                if check_djb2(candidate, 0x7C9A7F23):
                    print(f"FOUND Chunk 1: {''.join(chr(c) for c in candidate)}")
                    
    print("\n--- Solving Chunk 2 ---")
    # Constraint: b4 + b7 == 194
    # Target Hash: 0x7C94FC69
    for b4 in charset:
        # Apply ADD constraint: b7 = 194 - b4
        b7 = (194 - b4) & 0xFF
        if not (32 <= b7 <= 126): continue
        
        for b5 in charset:
            for b6 in charset:
                candidate = [b4, b7, b5, b6]
                if check_djb2(candidate, 0x7C94FC69):
                    print(f"FOUND Chunk 2: {''.join(chr(c) for c in candidate)}")

if __name__ == "__main__":
    solve_chunks()