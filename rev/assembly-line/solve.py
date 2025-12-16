from z3 import *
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

operations = list(map(lambda x: x.strip("\n").split("\n"), open("out.txt", "r").read().split("AND\nPRINT STACK")))
operations.pop()
for val in operations:
	assert val[-1] in [OP_EQ, OP_NE, OP_GT, OP_LT]
# # get maximum loaded index = 20
# max_idx = 0
# for row in operations:
# 	args = row.split()
# 	if args[0] == OP_IDX:
# 		max_idx = max(max_idx, int(args[1], 16))

# print(max_idx)

inp = [BitVec(f"x{i}", 32) for i in range(21)]
solver = Solver()

def get_num(line):
	global inp
	cur_instr, val = line.split()
	assert cur_instr in [OP_IDX, OP_IMM]
	if cur_instr == OP_IDX:
		return inp[int(val, 16)]
	return int(val, 16)

def get_part(operation, idx):
	global inp, solver
	# check if it is obtained from op
	ops = [OP_MULT, OP_SUB, OP_DIV, OP_ADD, OP_AND, OP_OR, OP_XOR]
	if idx + 2 < len(operation) and operation[idx + 2] in ops:
		# parse
		num1 = get_num(operation[idx])
		num2 = get_num(operation[idx+1])

		if operation[idx+2] == OP_MULT:
			part = num1 * num2
		if operation[idx+2] == OP_SUB:
			part = num1 - num2
		if operation[idx+2] == OP_DIV:
			part = num1 // num2
		if operation[idx+2] == OP_ADD:
			part = num1 + num2
		if operation[idx+2] == OP_OR:
			part = num1 | num2
		if operation[idx+2] == OP_AND:
			part = num1 & num2
		if operation[idx+2] == OP_XOR:
			part = num1 ^ num2
		return part, idx+3


	else:  # obtained directly from idx/load
		val = get_num(operation[idx])
		return val, idx+1

def add_constraint(operation):
	global inp, solver
	'''
	all operations are in the format
	num1 num2 cond
	nums might be obtained directly from idx/IMM, or from "A B op"
	op is one of [OP_MULT, OP_SUB, OP_DIV, OP_ADD, OP_AND, OP_OR, OP_XOR]
	cond is one of [OP_EQ, OP_NE, OP_GT, OP_LT]
	'''
	cond = operation[-1]

	idx = 0
	part1, idx = get_part(operation, idx)
	part2, idx = get_part(operation, idx)

	if cond == OP_EQ:
		solver.add(part1 == part2)
	elif cond == OP_NE:
		solver.add(part1 != part2)
	elif cond == OP_GT:
		solver.add(UGT(part1, part2))
	elif cond == OP_LT:
		solver.add(ULT(part1, part2))


for i in range(len(inp)):
	solver.add(inp[i] < 256)

for operation in operations:
	add_constraint(operation)
#print(solver)
if solver.check() == sat:
	model = solver.model()
	result = []
	for i in range(len(inp)):
		result.append(model.evaluate(inp[i]).as_long())

	print("Answer found:", bytes(result).decode())
else:
	print("No solution found")

# Answer found: pastebin.com/0310tMsz
# Flag: blahaj{00h_7H3m_84nDs_y34h_1_c0M3_c0lL3c7_w3_m4k3_17_sPL4sh_7h3s3_F0R7Y_84ndS_7HR33_HuNDR3D_R4cK5}