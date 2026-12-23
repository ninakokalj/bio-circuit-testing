import copy

from biotest.circuits import NOT_CIRCUIT, NOT_SPEC
from biotest.oracle import check_trace
from biotest.simulate import load, simulate_sequence

steps = [(0,), (1,), (0,)]

# reference model
r = load(NOT_CIRCUIT)
result = simulate_sequence(r, NOT_SPEC, steps)
for c in check_trace(result.trace, NOT_SPEC, steps):
    print(c)

# mutant -> repression flipped to activation
mutant = copy.deepcopy(NOT_CIRCUIT)
mutant.regulations[0].type = "activation"
r = load(mutant)
result = simulate_sequence(r, NOT_SPEC, steps)
print()
for c in check_trace(result.trace, NOT_SPEC, steps):
    print(c)