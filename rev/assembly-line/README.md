# assembly-line
## Objective
Disclaimer: I didn't solve this during the competition.

For this challenge, we are greeted with **100** ELF binaries that all slightly differ.
There is also a runner script `check_flag.sh` that converts our input to space separated integers, then recursively pipes the output of the previous worker to the next worker.

The check succeeds if the final output ends with `1 i`.

## Analysing the workers

First, we can decompile `worker_0` to get a feel for what each worker does.
The main function contains 3 functions:
1. init_vm - Initialise current index to 0 and pointer to encrypted `bytecode`
2. read_input_into_stack - Reads the input as space separated integers, using "i" as the terminator
3. run_vm - Decrypts bytecode using a single-byte XOR key and runs it against custom opcodes.

So the workers operate on a **stack-based VM with custom opcodes**.

For `worker_0`, here is the list of opcodes:
|Opcode|Operation|Additional arguments|
|-|-|-|
|`q`|GT|-|
|`p`|MULT|-|
|`o`|LT|-|
|`n`|AND|-|
|`m`|NE|-|
|`l`|IMM|32-bit integer in big endian. Pushes the value onto the stack|
|`k`|SUB|-|
|`j`|OR|-|
|`i`|IDX|1 byte representing index to push. Pushes stack[idx] onto the stack|
|`h`|EQ|-|
|`g`|DIV|-|
|`f`|XOR|-|
|`e`|ADD|-|
|`\xFF`|PRINT|-|

Each worker iterates through the bytecode and stops after it reaches the PRINT operation. This is how the state of the stack is maintained between workers.

Example:
Let's say our input is: `1 2 3 i`. Here is the implementation:
- 3 is the top of the stack
- stack[0] is 1

Now that we know how an individual worker roughly works, we can compare it to another worker, like `worker_1`.

Here are the comparisons:
1. Both have encrypted bytecode at offset 0x4010
2. Both have XOR key at offset 0x149D (in the XOR instruction)
3. Permutation of opcodes. While the set of operations remain the same, each opcode corresponds to a different operation (other than `\xFF`). For example, opcode `q` represents GT in `worker_0` and MULT in `worker_1` 

To solve the challenge, we need to extract all the operations and get the constraints on our input stack state.

## Solving the challenge

The encrypted bytecode and XOR key are straightforward to extract. The difficulty lies in mapping the opcode to the operation.

At first I thought we need to analyze the instructions in each case, but it is actually simpler than that.

If we observe the raw assembly instructions, the jumps look like this (for `worker_0`):
```asm
.text:00000000000014BF                 cmp     eax, 0FFh
.text:00000000000014C4                 jz      loc_2691
.text:00000000000014CA                 cmp     eax, 0FFh
.text:00000000000014CF                 jg      loc_2939
.text:00000000000014D5                 cmp     eax, 71h ; 'q'
.text:00000000000014D8                 jz      loc_242B
.text:00000000000014DE                 cmp     eax, 71h ; 'q'
.text:00000000000014E1                 jg      loc_2939
.text:00000000000014E7                 cmp     eax, 70h ; 'p'
.text:00000000000014EA                 jz      loc_1A1E
.text:00000000000014F0                 cmp     eax, 70h ; 'p'
.text:00000000000014F3                 jg      loc_2939
.text:00000000000014F9                 cmp     eax, 6Fh ; 'o'
.text:00000000000014FC                 jz      loc_22EE
.text:0000000000001502                 cmp     eax, 6Fh ; 'o'
.text:0000000000001505                 jg      loc_2939
...
.text:00000000000015AD                 cmp     eax, 64h ; 'd'
.text:00000000000015B0                 jz      loc_2568
.text:00000000000015B6                 cmp     eax, 65h ; 'e'
.text:00000000000015B9                 jz      loc_17AA
.text:00000000000015BF                 jmp     loc_2939
```
For `worker_1`:
```
.text:00000000000014BF                 cmp     eax, 0FFh
.text:00000000000014C4                 jz      loc_2691
.text:00000000000014CA                 cmp     eax, 0FFh
.text:00000000000014CF                 jg      loc_2939
.text:00000000000014D5                 cmp     eax, 71h ; 'q'
.text:00000000000014D8                 jz      loc_1A1E
.text:00000000000014DE                 cmp     eax, 71h ; 'q'
.text:00000000000014E1                 jg      loc_2939
.text:00000000000014E7                 cmp     eax, 70h ; 'p'
.text:00000000000014EA                 jz      loc_22EE
.text:00000000000014F0                 cmp     eax, 70h ; 'p'
.text:00000000000014F3                 jg      loc_2939
.text:00000000000014F9                 cmp     eax, 6Fh ; 'o'
.text:00000000000014FC                 jz      loc_27E6
.text:0000000000001502                 cmp     eax, 6Fh ; 'o'
.text:0000000000001505                 jg      loc_2939
...
.text:00000000000015AD                 cmp     eax, 64h ; 'd'
.text:00000000000015B0                 jz      loc_1E02
.text:00000000000015B6                 cmp     eax, 65h ; 'e'
.text:00000000000015B9                 jz      loc_18E5
.text:00000000000015BF                 jmp     loc_2939
```

Rather than having each opcode jump to a fixed offset, the operations are set in place, while the jump offsets change!

So we can just analyze one worker to determine the addresses of each operation, then for each worker, map the address to the corresponding operation!

Another problem is that these addresses are not constant for all workers. 
- For example, PRINT is located at `loc_2691` for worker_0, but `loc_268D` for worker_3.
- Luckily, they are located at fixed offsets from one another. So we can just compare them to the address of the "fail" address. For worker_0, this would be `loc_2939`. Using their offsets from the fail address, we can hardcode a mapping table mapping offsets to their operations.
```py
mappings = {
	-680: OP_PRINT,
	-1294: OP_GT,
	-3867: OP_MULT,
	-1611: OP_LT,
	-3184: OP_AND,
	-1928: OP_NE,
	-4981: OP_IMM,
	-4180: OP_SUB,
	-2871: OP_OR,
	-339: OP_IDX,
	-2245: OP_EQ,
	-3553: OP_DIV,
	-2558: OP_XOR,
	-977: OP_NOT,
	-4495: OP_ADD
}
```

Finally, one last problem is that sometimes the `jz` instruction is missing for the last opcode `e`. To resolve this, we just need to find which operation is missing from the ones that we have already parsed.

With that, we are basically done with the first part! We can write a script `parse.py` to get all the instructions.
```sh
python parse.py > out.txt
```

### Analysing the instructions
Looking at individual workers, each worker implements a single constraint. For worker_0, this would be:
```
IDX 0xd
IDX 0x12
MULT
IMM 0xe70
EQ
AND
PRINT STACK
```

An observation I made is that all constraints are in the form: `<part1> <cond> <part2>`
- Each `part` can be obtained either directly using `IDX`/`IMM`, or undergoing some operation
- `cond` can be one of `EQ`, `NE`, `GT`, `LT` (Note that `GT` and `LT` are unsigned operations)

We can see that the maximum index accessed is 20. Meaning that our input is 21 characters long.

Luckily, there is nothing too complicated, and as long as we formulate the constraints, we can pass into z3. The script is in `solve.py`.

z3 finds the solution: `pastebin.com/0310tMsz`

Flag: `blahaj{00h_7H3m_84nDs_y34h_1_c0M3_c0lL3c7_w3_m4k3_17_sPL4sh_7h3s3_F0R7Y_84ndS_7HR33_HuNDR3D_R4cK5}`