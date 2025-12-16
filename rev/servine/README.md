# servine
We are given a single file `main.cpython-312.pyc`.

Decompile the file using pycdc:
```sh
pycdc main.cpython-312.pyc > decompiled.py
```

During the competition, this didn't fully work for me, so I used python's built-in `dis.dis` to disassemble and throw to AI studio which works as well.

But if it manages to decompile fully, it is quite straightforward.

The main check function `bullet_seed` takes our input (maximum 64 characters), splits it into 16 32-bit integers, does some "random" operations on it and checks it against output. So it's quite a standard rev challenge. 

The seed used is hardcoded `random.seed(b'servine')` which means we can replicate all random functions. 

In `decompiled.py` we can see there are 5 main operations:
1. xor
2. `vine_whip`
3. multiply
4. add
5. shuffle

Looking at the custom functions defined `vine_whip` and `leech_seed`, we see that these are just rotate-left and rotate-right functions respectively. So to reverse `vine_whip` we can just call `leech_seed`

Another thing to take note is that the random operations must be done in order! So we need to generate the numbers in the order: **xor, multiply, add, shuffle** and store the results somewhere.

Most of the functions can be reversed directly other than multiply, because some information is lost. For this, we need to use z3.

Since multiply is not one-to-one, we can iterate through the different possibilities using a technique called "model blocking", which means adding a constraint after checking the solution so that we avoid it when solving again.
```py
    # === block this model ===
    solver.add(
        Or(*[
            original[i] != model.eval(original[i])
            for i in range(16)
        ])
    )
```

Printing only valid solutions, we get the flag: `blahaj{tH3_gR4SS_1S_alw4y5_GR33N3R_0n_th3_m30w3r_siiii11ii111de}`