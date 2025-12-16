from pwn import *

def get_xor_key(contents):
	return contents[0x149D]

OP_PRINT = "PRINT STACK"
OP_GT = "GT"
OP_MULT = "MULT"
OP_LT = "LT"
OP_AND = "AND"
OP_NE = "NE"
OP_IMM = "IMM"
OP_SUB = "SUB"
OP_OR = "OR"
OP_IDX = "IDX"
OP_EQ = "EQ"
OP_DIV = "DIV"
OP_XOR = "XOR"
OP_NOT = "NOT"
OP_ADD = "ADD"

# obtain from disasm pwntools function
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

context.update(arch='amd64', os='linux')
def parse_worker(idx):
	contents = open(f"./workers/worker_{idx}", "rb").read()

	key = get_xor_key(contents)

	to_disassemble = contents[0x14BF:0x15BF]
	result = disasm(to_disassemble).split("\n")
	#print("\n".join(result))
	opcodes = {}

	fail_addr = int(result[3].split()[-1], 16)
	for i, row in enumerate(result):
		if "je" in row:
			opcode = int(result[i-1].split()[-1], 16)
			opcodes[opcode] = mappings[int(row.split()[-1], 16) - fail_addr]

	if len(opcodes) < 15:
		# find missing one
		ops = {}
		for k, v in mappings.items():
			ops[v] = False

		for opcode, v in opcodes.items():
			ops[v] = True

		for k, v in ops.items():
			if v == False:
				opcodes[0x65] = k

	assert len(opcodes) == 15
	bytecode_idx = 0x4010
	#print(decoded)
	while True:
		operation = opcodes[contents[bytecode_idx] ^ key] 

		bytecode_idx += 1
		if operation == OP_IMM:
			print(operation, hex(int.from_bytes(xor(contents[bytecode_idx:bytecode_idx+4], key))))
			bytecode_idx += 4
		elif operation == OP_IDX:
			print(operation, hex(contents[bytecode_idx] ^ key))
			bytecode_idx += 1
		elif operation == OP_PRINT:
			print(operation)
			return
		else:
			print(operation)

for i in range(100):
	parse_worker(i)
