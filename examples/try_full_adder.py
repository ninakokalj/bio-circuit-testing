import itertools

from biotest.circuits import FULL_ADDER_CIRCUIT, FULL_ADDER_SPEC
from biotest.suite import TestCase, run_suite

combos = list(FULL_ADDER_SPEC.truth_table)

# each combination once, from the initial state
single = [TestCase([bits]) for bits in combos]
result = run_suite(FULL_ADDER_CIRCUIT, FULL_ADDER_SPEC, single)
print(result.checks)
print("single all passed:", result.all_passed)

# all ordered pairs of different combinations
pairs = [TestCase([a, b]) for a, b in itertools.permutations(combos, 2)]
result = run_suite(FULL_ADDER_CIRCUIT, FULL_ADDER_SPEC, pairs)
print("transitions all passed:", result.all_passed, "| segments:", result.n_segments)