import pandas as pd
import pytest

from biotest.oracle import UNDEFINED, check_trace, read_logic
from biotest.spec import CircuitSpec

SPEC = CircuitSpec(
    name="dummy",
    inputs=["A"],
    outputs=["Y"],
    truth_table={(0,): (1,), (1,): (0,)},
)


@pytest.mark.parametrize("values, expected", [
    ([0.0, 1.0, 0.5], 0),              # clearly low
    ([99.0, 100.0, 98.5], 1),          # clearly high
    ([50.0, 50.0, 50.0], UNDEFINED),   # between the thresholds
    ([30.0, 30.0], 0),                 # exactly at thr_low
    ([70.0, 70.0], 1),                 # exactly at thr_high
    ([100.0, 100.0, 20.0], UNDEFINED), # falls through the band inside the window
    ([20.0, 20.0, 80.0], UNDEFINED),   # rises through the band inside the window
])
def test_read_logic(values, expected):
    assert read_logic(pd.Series(values), SPEC) == expected


def make_trace(segment_values: list[list[float]]) -> pd.DataFrame:
    rows = []
    for i, values in enumerate(segment_values):
        t0 = i * SPEC.segment_length
        rows.append({"time": t0, "Y": 0.0, "segment": i})
        for value in values:
            rows.append({"time": t0 + SPEC.t_settle, "Y": value, "segment": i})
    return pd.DataFrame(rows)


def test_check_trace_passes_on_correct_outputs():
    steps = [(0,), (1,)]
    trace = make_trace([[100.0], [1.0]])
    checks = check_trace(trace, SPEC, steps)
    assert [c.passed for c in checks] == [True, True]
    assert [c.observed for c in checks] == [(1,), (0,)]


def test_check_trace_ignores_settling_phase():
    steps = [(0,)]
    trace = pd.DataFrame([
        {"time": 0.0, "Y": 0.0, "segment": 0},
        {"time": 5.0, "Y": 0.0, "segment": 0},
        {"time": 10.0, "Y": 100.0, "segment": 0},
        {"time": 15.0, "Y": 100.0, "segment": 0},
    ])
    assert check_trace(trace, SPEC, steps)[0].passed


def test_check_trace_fails_on_wrong_output():
    steps = [(0,)]
    checks = check_trace(make_trace([[1.0]]), SPEC, steps)
    assert not checks[0].passed
    assert checks[0].expected == (1,) and checks[0].observed == (0,)


def test_undefined_output_fails():
    steps = [(0,)]
    checks = check_trace(make_trace([[50.0]]), SPEC, steps)
    assert not checks[0].passed
    assert checks[0].observed == (UNDEFINED,)


def test_settle_time_is_measured_over_the_whole_segment():
    steps = [(0,)]
    trace = pd.DataFrame([
        {"time": 0.0, "Y": 0.0, "segment": 0},
        {"time": 5.0, "Y": 50.0, "segment": 0},
        {"time": 10.0, "Y": 100.0, "segment": 0},
        {"time": 15.0, "Y": 100.0, "segment": 0},
    ])
    check = check_trace(trace, SPEC, steps)[0]
    assert check.passed
    assert check.settle_times == (10.0,)


def test_settle_time_is_none_when_output_never_settles():
    steps = [(0,)]
    trace = pd.DataFrame([
        {"time": 0.0, "Y": 0.0, "segment": 0},
        {"time": 10.0, "Y": 50.0, "segment": 0},
        {"time": 15.0, "Y": 50.0, "segment": 0},
    ])
    assert check_trace(trace, SPEC, steps)[0].settle_times == (None,)