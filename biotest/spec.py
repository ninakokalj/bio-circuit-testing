from dataclasses import dataclass


@dataclass
class CircuitSpec:
    name: str
    inputs: list[str]
    outputs: list[str]
    truth_table: dict[tuple[int, ...], tuple[int, ...]]
    low: float = 0.0          # input concentration for logical 0
    high: float = 100.0       # input concentration for logical 1
    thr_low: float = 30.0     # output <= thr_low  -> logical 0
    thr_high: float = 70.0    # output >= thr_high -> logical 1
    t_settle: float = 10.0    # wait time before checking
    t_window: float = 5.0     # length of the checking window

    @property
    def segment_length(self) -> float:
        return self.t_settle + self.t_window

    def input_concentrations(self, bits: tuple[int, ...]) -> dict[str, float]:
        return {name: (self.high if b else self.low) for name, b in zip(self.inputs, bits)}