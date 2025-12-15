import struct

def solve_chunk(chunk_name, target_s1, target_s2, target_hash):
    print(f"--- Solving {chunk_name} ---")
    
    # Iterate only the first 2 bytes (95 * 95 = 9025 iterations)
    for b0 in range(32, 127):
        for b1 in range(32, 127):
            
            # --- 1. Math Solve for Adler-32 (O(1)) ---
            # Standard Adler Logic:
            # S1 = 1 + Sum(bytes)
            # S2 = Size + Sum(Size-i * bytes[i])
            # For 4 bytes:
            # S1 = 1 + b0 + b1 + b2 + b3
            # S2 = 4 + 4*b0 + 3*b1 + 2*b2 + 1*b3
            
            # Calculate remainders required for b2 and b3
            req_sum_b2_b3 = target_s1 - (1 + b0 + b1)
            req_weighted_sum = target_s2 - (4 + 4*b0 + 3*b1)
            
            # Linear Algebra:
            # (2*b2 + b3) - (b2 + b3) = b2
            b2 = req_weighted_sum - req_sum_b2_b3
            b3 = req_sum_b2_b3 - b2
            
            # Check if calculated bytes are valid ASCII
            if 32 <= b2 <= 126 and 32 <= b3 <= 126:
                candidate = bytes([b0, b1, b2, b3])
                
                # --- 2. Verify with Custom Hash ---
                # Based on sub_4C13 analysis: H = (H * Char) ^ Char
                h = 0x811C9DC5
                for char in candidate:
                    h = (h * char) & 0xFFFFFFFF
                    h ^= char
                
                if h == target_hash:
                    print(f"FOUND: {candidate.decode('ascii')}")
                    return candidate.decode('ascii')

# --- Targets from ASM ---
# Chunk 3:
# Adler: AX=0x162 (354), DX=0x3C7 (967)
# Hash:  AX=0xFEEE, DX=0xCA21 -> 0xCA21FEEE
solve_chunk("Chunk 3", 354, 967, 0xCA21FEEE)

# Chunk 4:
# Adler: AX=0x155 (341), DX=0x30D (781)
# Hash:  AX=0xE67E, DX=0x9D35 -> 0x9D35E67E
solve_chunk("Chunk 4", 341, 781, 0x9D35E67E)