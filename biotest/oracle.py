from dataclasses import dataclass

import pandas as pd

from biotest.spec import CircuitSpec

UNDEFINED = -1


@dataclass
class SegmentCheck:
    segment: int
    inputs: tuple[int, ...]
    expected: tuple[int, ...]
    observed: tuple[int, ...]
    passed: bool
    settle_times: tuple[float | None, ...]


def read_logic(values: pd.Series, spec: CircuitSpec) -> int:
    if values.max() <= spec.thr_low:
        return 0
    if values.min() >= spec.thr_high:
        return 1
    return UNDEFINED


def settle_time(
        times: pd.Series, 
        values: pd.Series, 
        spec: CircuitSpec,
        expected: int
) -> float | None:
    # time after which the output stays on the expected side of its threshold
    if expected == 0:
        good = (values <= spec.thr_low).to_numpy()
    elif expected == 1:
        good = (values >= spec.thr_high).to_numpy()
    else:
        return None

    t0 = times.iloc[0]
    for i in range(len(good)):
        if good[i:].all():
            return float(times.iloc[i] - t0)
    return None


def check_trace(
    trace: pd.DataFrame, 
    spec: CircuitSpec,
    steps: list[tuple[int, ...]]
) -> list[SegmentCheck]:
    checks = []
    
    for i, bits in enumerate(steps):
        # checking window of segment i
        segment = trace[trace["segment"] == i]
        t_start = segment["time"].iloc[0]
        
        # compare each output (0, 1, UNDEFINED) with the truth table
        window = segment[segment["time"] >= t_start + spec.t_settle]
        observed = tuple(read_logic(window[out], spec) for out in spec.outputs)
        expected = spec.truth_table[bits]

        # for analysing undetected mutants
        settle_times = tuple(
            settle_time(segment["time"], segment[out], spec, e)
            for out, e in zip(spec.outputs, expected)
        )

        checks.append(
            SegmentCheck(i, bits, expected, observed, observed == expected, settle_times)
        )

    return checks

        