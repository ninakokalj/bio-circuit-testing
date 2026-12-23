from biotest.circuits import FULL_ADDER_CIRCUIT, FULL_ADDER_SPEC
from biotest.generators import exhaustive_tests, random_tests
from biotest.suite import run_suite

tests = exhaustive_tests(FULL_ADDER_SPEC)
print("exhaustive:", [t.steps[0] for t in tests])

tests = random_tests(FULL_ADDER_SPEC, budget=8, seed=1)
combos = [t.steps[0] for t in tests]
print("random:    ", combos)
print("distinct combinations:", len(set(combos)), "of 8")

result = run_suite(FULL_ADDER_CIRCUIT, FULL_ADDER_SPEC, tests)
print("all passed:", result.all_passed, "| segments:", result.n_segments)