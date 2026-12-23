from biotest.circuits import NOT_CIRCUIT, NOT_SPEC
from biotest.simulate import load, simulate_sequence

r = load(NOT_CIRCUIT)
result = simulate_sequence(r, NOT_SPEC, [(0,), (1,), (0,)])

print(result.ok, result.error)
print(result.trace.groupby("segment")["Y"].last())