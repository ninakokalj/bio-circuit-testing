import copy

from biotest.circuits import NOT_CIRCUIT, NOT_SPEC, XOR_SPEC, FULL_ADDER_CIRCUIT, FULL_ADDER_SPEC
from biotest.generators import exhaustive_tests, sequence_tests
from biotest.suite import run_suite

# two-input circuit
tour = sequence_tests(XOR_SPEC, seed=1)[0].steps
print("XOR tour:", tour)
transitions = set(zip(tour, tour[1:]))
print("segments:", len(tour), "| distinct transitions:", len(transitions), "of", 4 * 3)

tests = sequence_tests(FULL_ADDER_SPEC, seed=1)
result = run_suite(FULL_ADDER_CIRCUIT, FULL_ADDER_SPEC, tests)
print("full adder tour passed:", result.all_passed, "| segments:", result.n_segments)

# slow-degradation NOT mutant:
# exhaustive vs sequence
mutant = copy.deepcopy(NOT_CIRCUIT)
mutant.genes[0].delta = 0.1
for name, gen in [("exhaustive", exhaustive_tests), ("sequence", sequence_tests)]:
    result = run_suite(mutant, NOT_SPEC, gen(NOT_SPEC, seed=1))
    print(f"{name}: segments = {result.n_segments}, mutant detected = {not result.all_passed}")