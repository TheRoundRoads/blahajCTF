function solve() {
    const targetString = "e2J=5QqG=a2ybhR2ZyXFumxY";
    let arr = targetString.split('');
    const seed = 0x2c7175; // 2912629

    // 1. Replicate the PRNG function exactly
    function prng_val(seed_input) {
        var a = seed_input;
        a = Math.imul(a ^ a >>> 15, a | 1);
        a ^= a + Math.imul(a ^ a >>> 7, a | 61);
        return ((a ^ a >>> 14) >>> 0) / 4294967296;
    }

    // 2. Generate the sequence of swaps
    // We must run the logic FORWARD to know which indices were swapped,
    // then apply them in REVERSE to undo it.
    let accumulator = seed + 0x6d2b79f5;
    let len = arr.length;
    let swaps = [];

    // Simulate the exact state updates of the shuffle loop
    let currentLen = len;
    while (currentLen !== 0) {
        accumulator += 0x6d2b79f5;
        let randomFloat = prng_val(accumulator);
        let swapIndex = Math.floor(randomFloat * currentLen);
        currentLen--;
        
        // Record the swap: (index A <-> index B)
        swaps.push({ a: currentLen, b: swapIndex });
    }

    // 3. Apply swaps in REVERSE order (Last In, First Out)
    for (let i = swaps.length - 1; i >= 0; i--) {
        let pair = swaps[i];
        let temp = arr[pair.a];
        arr[pair.a] = arr[pair.b];
        arr[pair.b] = temp;
    }

    const unshuffled = arr.join('');
    console.log("Unshuffled Base64:", unshuffled);

    // 4. Base64 Decode
    const flag = Buffer.from(unshuffled, 'base64').toString('utf-8');
    console.log("Flag:", flag);
}

solve();