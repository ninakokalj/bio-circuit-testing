from biotest.spec import CircuitSpec
from biotest.suite import TestCase


def covered_combinations(tests: list[TestCase]) -> set[tuple[int, ...]]:
    return {bits for test in tests for bits in test.steps}


def covered_transitions(tests: list[TestCase]) -> set[tuple[tuple[int, ...], tuple[int, ...]]]:
    # consecutive segments within one test
    return {(a, b) for test in tests for a, b in zip(test.steps, test.steps[1:]) if a != b}


def combination_coverage(spec: CircuitSpec, tests: list[TestCase]) -> float:
    n_combinations = 2 ** len(spec.inputs)
    return len(covered_combinations(tests)) / n_combinations


def transition_coverage(spec: CircuitSpec, tests: list[TestCase]) -> float:
    k = 2 ** len(spec.inputs)
    # all ordered pairs of distinct combinations
    n_transitions = k * (k - 1)
    return len(covered_transitions(tests)) / n_transitions