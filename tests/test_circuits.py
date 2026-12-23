import copy

import pytest

from biotest import circuits
from biotest.generators import all_combinations, exhaustive_tests, sequence_tests
from biotest.suite import run_suite

CIRCUITS = [
    (circuits.NOT_CIRCUIT, circuits.NOT_SPEC),
    (circuits.AND_CIRCUIT, circuits.AND_SPEC),
    (circuits.XOR_CIRCUIT, circuits.XOR_SPEC),
    (circuits.HALF_ADDER_CIRCUIT, circuits.HALF_ADDER_SPEC),
    (circuits.FULL_ADDER_CIRCUIT, circuits.FULL_ADDER_SPEC),
]
IDS = [spec.name for _, spec in CIRCUITS]


@pytest.mark.parametrize("circuit, spec", CIRCUITS, ids=IDS)
def test_spec_matches_circuit(circuit, spec):
    assert spec.inputs == circuit.inputs
    assert spec.outputs == circuit.outputs
    assert set(spec.truth_table) == set(all_combinations(spec))
    assert all(len(outputs) == len(spec.outputs) for outputs in spec.truth_table.values())


@pytest.mark.parametrize("circuit, spec", CIRCUITS, ids=IDS)
def test_reference_passes_exhaustive_tests(circuit, spec):
    result = run_suite(circuit, spec, exhaustive_tests(spec))
    assert result.all_passed, result.checks[~result.checks["passed"]]


@pytest.mark.parametrize("circuit, spec", CIRCUITS, ids=IDS)
def test_reference_passes_full_transition_tour(circuit, spec):
    result = run_suite(circuit, spec, sequence_tests(spec, seed=0))
    assert result.all_passed, result.checks[~result.checks["passed"]]


@pytest.mark.parametrize("circuit, spec", CIRCUITS, ids=IDS)
def test_flipped_regulation_is_detected(circuit, spec):
    mutant = copy.deepcopy(circuit)
    regulation = mutant.regulations[0]
    regulation.type = "repression" if regulation.type == "activation" else "activation"
    result = run_suite(mutant, spec, exhaustive_tests(spec))
    assert not result.all_passed


def test_slow_degradation_is_missed_by_exhaustive_but_caught_by_sequence():
    mutant = copy.deepcopy(circuits.NOT_CIRCUIT)
    mutant.genes[0].delta = 0.1
    spec = circuits.NOT_SPEC
    assert run_suite(mutant, spec, exhaustive_tests(spec)).all_passed
    assert not run_suite(mutant, spec, sequence_tests(spec, seed=0)).all_passed


def test_unsimulable_model_is_reported_not_raised():
    broken = copy.deepcopy(circuits.NOT_CIRCUIT)
    broken.genes[0].name = "2bad"
    result = run_suite(broken, circuits.NOT_SPEC, exhaustive_tests(circuits.NOT_SPEC))
    assert not result.sim_ok
    assert result.error
    assert not result.all_passed