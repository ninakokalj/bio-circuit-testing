from dataclasses import dataclass
from typing import Literal


@dataclass
class Gene:
    name: str
    alpha: float                          # production rate (max)
    delta: float                          # degradation rate
    initial_concentration: float = 0.0
    logic: Literal["and", "or"] = "and"   # how multiple regulators combine


@dataclass
class Regulation:
    source: str                           # regulator (input or gene)
    target: str                           # regulated gene
    type: Literal["activation", "repression"]
    K: float                              # source concentration at half effect
    n: float                              # Hill coefficient (steepness)


@dataclass
class Circuit:
    name: str
    genes: list[Gene]
    regulations: list[Regulation]
    inputs: list[str]
    outputs: list[str]

    def regulators_of(self, gene_name: str) -> list[Regulation]:
        return [r for r in self.regulations if r.target == gene_name]

    def to_antimony(self) -> str:
        lines = [f"model {self.name}"]

        lines.append("  // inputs")
        for x in self.inputs:
            lines.append(f"  species ${x} = 0;")

        lines.append("  // genes")
        for g in self.genes:
            lines.append(f"  species {g.name} = {g.initial_concentration};")
            lines.append(f"  alpha_{g.name} = {g.alpha};")
            lines.append(f"  delta_{g.name} = {g.delta};")

        lines.append("  // regulations")
        for r in self.regulations:
            lines.append(f"  K_{r.source}_{r.target} = {r.K};")
            lines.append(f"  n_{r.source}_{r.target} = {r.n};")

        lines.append("  // reactions")
        for g in self.genes:
            lines.append(f"  J_prod_{g.name}: -> {g.name}; {self._production(g)};")
            lines.append(f"  J_deg_{g.name}: {g.name} -> ; delta_{g.name} * {g.name};")

        lines.append("end")
        return "\n".join(lines)

    def _production(self, g: Gene) -> str:
        regs = self.regulators_of(g.name)
        if not regs:
            return f"alpha_{g.name}"
        terms = [_hill(r) for r in regs]
        if g.logic == "and":
            return f"alpha_{g.name} * " + " * ".join(terms)
        return f"alpha_{g.name} * (1 - " + " * ".join(f"(1 - {t})" for t in terms) + ")"


def _hill(r: Regulation) -> str:
    K = f"K_{r.source}_{r.target}"
    n = f"n_{r.source}_{r.target}"
    x = r.source
    if r.type == "activation":
        return f"({x}^{n} / ({K}^{n} + {x}^{n}))"
    return f"({K}^{n} / ({K}^{n} + {x}^{n}))"