from dataclasses import dataclass

import numpy as np
import pandas as pd
import tellurium as te

from biotest.model import Circuit
from biotest.spec import CircuitSpec


@dataclass
class SimulationResult:
    ok: bool
    trace: pd.DataFrame | None
    error: str | None = None


def load(circuit: Circuit):
    return te.loada(circuit.to_antimony())


def simulate_sequence(
    r, 
    spec: CircuitSpec, 
    steps: list[tuple[int, ...]],
    points_per_segment: int = 50
) -> SimulationResult:

    # reset species to initial values once per test case
    r.reset()
    frames = []
    t = 0.0

    try:
        # map logical input bits to concentrations and apply them
        for i, bits in enumerate(steps):
            concentrations = spec.input_concentrations(bits)
            for name, value in concentrations.items():
                r[name] = value

            # simulate one segment, continuing from the current state
            t_end = t + spec.segment_length
            data = r.simulate(t, t_end, points_per_segment, ["time"] + spec.outputs)

            # store segment data
            df = pd.DataFrame(data, columns=["time"] + spec.outputs)
            df["segment"] = i
            for name, value in concentrations.items():
                df[name] = value
            frames.append(df)
            t = t_end

    # report simulation failure
    except Exception as e:
        return SimulationResult(ok=False, trace=None, error=str(e))
    
    # reject results containing NaN or infinite output values
    trace = pd.concat(frames, ignore_index=True)
    if not np.isfinite(trace[spec.outputs].to_numpy()).all():
        return SimulationResult(ok=False, trace=trace, error="non-finite output values")
    
    return SimulationResult(ok=True, trace=trace)