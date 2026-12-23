from biotest.circuits import XOR_CIRCUIT, XOR_SPEC
from biotest.suite import TestCase, run_suite

print(XOR_CIRCUIT.to_antimony())
tests = [TestCase([bits]) for bits in XOR_SPEC.truth_table]
result = run_suite(XOR_CIRCUIT, XOR_SPEC, tests)
print(result.checks)
print("all passed:", result.all_passed)