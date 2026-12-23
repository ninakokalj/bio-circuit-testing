import pytest

from biotest.coverage import (
    combination_coverage, 
    covered_transitions,
    transition_coverage
)
from biotest.generators import (
    all_combinations, 
    exhaustive_tests, 
    random_tests,
    random_sequence_tests, 
    sequence_tests
)
from biotest.spec import CircuitSpec
from biotest.suite import TestCase


def make_spec(n_inputs: int) -> CircuitSpec:
    inputs = [f"I{i}" for i in range(n_inputs)]
    return CircuitSpec(name="dummy", inputs=inputs, outputs=["Y"], truth_table={})


SPEC2 = make_spec(2)
SPEC3 = make_spec(3)


def segments(tests: list[TestCase]) -> int:
    return sum(len(test.steps) for test in tests)


@pytest.mark.parametrize("n_inputs", [1, 2, 3])
def test_all_combinations_size(n_inputs):
    combos = all_combinations(make_spec(n_inputs))
    assert len(combos) == 2 ** n_inputs
    assert len(set(combos)) == len(combos)


def test_exhaustive_covers_everything_once():
    tests = exhaustive_tests(SPEC3)
    assert segments(tests) == 8
    assert all(len(test.steps) == 1 for test in tests)
    assert combination_coverage(SPEC3, tests) == 1.0
    # single-segment tests = no transitions
    assert transition_coverage(SPEC3, tests) == 0.0


def test_exhaustive_ignores_budget():
    assert exhaustive_tests(SPEC3, budget=100) == exhaustive_tests(SPEC3, budget=2)


@pytest.mark.parametrize("budget", [1, 5, 20])
def test_random_respects_budget(budget):
    tests = random_tests(SPEC3, budget=budget, seed=0)
    assert segments(tests) == budget
    assert transition_coverage(SPEC3, tests) == 0.0


def test_random_sequence_respects_budget():
    tests = random_sequence_tests(SPEC3, budget=20, seed=0)
    assert len(tests) == 1
    assert segments(tests) == 20


def test_random_sequence_has_no_repeated_combination():
    steps = random_sequence_tests(SPEC3, budget=50, seed=0)[0].steps
    assert all(a != b for a, b in zip(steps, steps[1:]))


@pytest.mark.parametrize("gen", [random_tests, random_sequence_tests, sequence_tests])
def test_same_seed_gives_same_tests(gen):
    assert gen(SPEC3, budget=20, seed=7) == gen(SPEC3, budget=20, seed=7)


def test_different_seeds_give_different_tours():
    tours = {tuple(sequence_tests(SPEC3, seed=s)[0].steps) for s in range(10)}
    assert len(tours) > 1


@pytest.mark.parametrize("spec", [SPEC2, SPEC3])
def test_full_tour_covers_every_transition_once(spec):
    k = 2 ** len(spec.inputs)
    tests = sequence_tests(spec, seed=0)
    steps = tests[0].steps
    assert segments(tests) == k * (k - 1) + 1
    assert len(covered_transitions(tests)) == k * (k - 1)
    assert transition_coverage(spec, tests) == 1.0
    assert combination_coverage(spec, tests) == 1.0
    pairs = list(zip(steps, steps[1:]))
    assert len(pairs) == len(set(pairs))


def test_tour_is_truncated_to_budget():
    tests = sequence_tests(SPEC3, budget=10, seed=0)
    assert segments(tests) == 10


def test_tour_is_not_extended_beyond_full_length():
    tests = sequence_tests(SPEC3, budget=1000, seed=0)
    assert segments(tests) == 8 * 7 + 1


def test_coverage_on_handmade_tests():
    tests = [TestCase([(0, 0), (0, 1)])]
    assert combination_coverage(SPEC2, tests) == 0.5
    assert transition_coverage(SPEC2, tests) == 1 / 12


def test_transitions_do_not_cross_test_boundaries():
    tests = [TestCase([(0, 0)]), TestCase([(0, 1)])]
    assert covered_transitions(tests) == set()


def test_repeated_combination_is_not_a_transition():
    tests = [TestCase([(0, 0), (0, 0)])]
    assert covered_transitions(tests) == set()