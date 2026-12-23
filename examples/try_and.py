from biotest.circuits import AND_CIRCUIT, AND_SPEC
from biotest.suite import TestCase, run_suite

print(AND_CIRCUIT.to_antimony())

tests = [TestCase([bits]) for bits in AND_SPEC.truth_table]
result = run_suite(AND_CIRCUIT, AND_SPEC, tests)
print(result.checks)
print("all passed:", result.all_passed)