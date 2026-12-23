from biotest.circuits import HALF_ADDER_CIRCUIT, HALF_ADDER_SPEC
from biotest.suite import TestCase, run_suite

print(HALF_ADDER_CIRCUIT.to_antimony())
tests = [TestCase([bits]) for bits in HALF_ADDER_SPEC.truth_table]
result = run_suite(HALF_ADDER_CIRCUIT, HALF_ADDER_SPEC, tests)
print(result.checks)
print("all passed:", result.all_passed)