from biotest.circuits import FULL_ADDER_SPEC
from biotest.coverage import combination_coverage, transition_coverage
from biotest.generators import (
    exhaustive_tests, 
    random_tests,
    random_sequence_tests, 
    sequence_tests
)

generators = {
    "exhaustive": exhaustive_tests,
    "random": random_tests,
    "random sequence": random_sequence_tests,
    "transition tour": sequence_tests,
}

for budget in [8, 16, 57]:
    print(f"budget = {budget}")
    for name, gen in generators.items():
        tests = gen(FULL_ADDER_SPEC, budget=budget, seed=1)
        segments = sum(len(t.steps) for t in tests)
        comb = combination_coverage(FULL_ADDER_SPEC, tests)
        trans = transition_coverage(FULL_ADDER_SPEC, tests)
        print(f"  {name:16} segments = {segments:2}  combinations = {comb:.2f}  transitions = {trans:.2f}")