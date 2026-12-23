import statistics

from biotest.circuits import FULL_ADDER_SPEC
from biotest.generators import random_sequence_tests, sequence_tests

budget = 57
for name, gen in [("random sequence", random_sequence_tests), ("transition tour", sequence_tests)]:
    covered = []
    for seed in range(100):
        steps = gen(FULL_ADDER_SPEC, budget=budget, seed=seed)[0].steps
        covered.append(len(set(zip(steps, steps[1:]))))
    print(f"{name}: mean distinct transitions = {statistics.mean(covered):.1f} of 56")