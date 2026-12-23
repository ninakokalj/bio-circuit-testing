import time
from dataclasses import dataclass

import pandas as pd

from biotest.model import Circuit
from biotest.oracle import check_trace
from biotest.simulate import load, simulate_sequence
from biotest.spec import CircuitSpec


@dataclass
class TestCase:
    __test__ = False
    steps: list[tuple[int, ...]]


@dataclass
class SuiteResult:
    checks: pd.DataFrame
    sim_ok: bool
    error: str | None
    load_time: float
    sim_time: float
    n_segments: int

    @property
    def all_passed(self) -> bool:
        return self.sim_ok and bool(self.checks["passed"].all())


def run_suite(circuit: Circuit, spec: CircuitSpec, tests: list[TestCase]) -> SuiteResult:
    n_segments = sum(len(test.steps) for test in tests)

    # load (and time load) the model
    t0 = time.perf_counter()
    try:
        r = load(circuit)
    except Exception as e:
        return SuiteResult(pd.DataFrame(), False, str(e), time.perf_counter() - t0, 0.0, n_segments)
    load_time = time.perf_counter() - t0

    rows = []
    sim_time = 0.0
    for test_id, test in enumerate(tests):
        t0 = time.perf_counter()
        result = simulate_sequence(r, spec, test.steps)
        sim_time += time.perf_counter() - t0

        # stop at first failed simulation
        if not result.ok:
            return SuiteResult(pd.DataFrame(rows), False, result.error, load_time, sim_time, n_segments)

        for c in check_trace(result.trace, spec, test.steps):
            rows.append({
                "test": test_id,
                "segment": c.segment,
                "inputs": c.inputs,
                "expected": c.expected,
                "observed": c.observed,
                "passed": c.passed,
                "settle_times": c.settle_times
            })

    return SuiteResult(pd.DataFrame(rows), True, None, load_time, sim_time, n_segments)