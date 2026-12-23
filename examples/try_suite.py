import copy

from biotest.circuits import NOT_CIRCUIT, NOT_SPEC
from biotest.suite import TestCase, run_suite

tests = [
    TestCase([(0,)]),
    TestCase([(1,)]),
    TestCase([(0,), (1,), (0,)]),
]

result = run_suite(NOT_CIRCUIT, NOT_SPEC, tests)
print(result.checks)
print("all passed:", result.all_passed, "| segments:", result.n_segments)
print(f"load: {result.load_time:.3f} s, simulation: {result.sim_time:.3f} s")

# mutant: slower degradation
mutant = copy.deepcopy(NOT_CIRCUIT)
mutant.genes[0].delta = 0.1
result = run_suite(mutant, NOT_SPEC, tests)
print()
print(result.checks)
print("all passed:", result.all_passed)