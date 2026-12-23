import itertools
import random

from biotest.spec import CircuitSpec
from biotest.suite import TestCase


def all_combinations(spec: CircuitSpec) -> list[tuple[int, ...]]:
    # all 2^n input combinations
    return list(itertools.product([0, 1], repeat=len(spec.inputs)))


def exhaustive_tests(
    spec: CircuitSpec, 
    budget: int | None = None,
    seed: int | None = None
) -> list[TestCase]:
    # fixed size 2^n
    return [TestCase([bits]) for bits in all_combinations(spec)]


def random_tests(
    spec: CircuitSpec, 
    budget: int, 
    seed: int | None = None
) -> list[TestCase]:
    # local generator
    rng = random.Random(seed)
    combos = all_combinations(spec)
    # one single-segment test per budget unit
    return [TestCase([rng.choice(combos)]) for _ in range(budget)]


def random_sequence_tests(spec: CircuitSpec, budget: int, seed: int | None = None) -> list[TestCase]:
    rng = random.Random(seed)
    combos = all_combinations(spec)
    steps = [rng.choice(combos)]
    # next step is a rnd combination different from the previous one
    while len(steps) < budget:
        steps.append(rng.choice([c for c in combos if c != steps[-1]]))
    return [TestCase(steps)]


def transition_tour(
    combos: list[tuple[int, ...]], 
    rng: random.Random
) -> list[tuple[int, ...]]:
    # Hierholzer's algorithm
    # -> Eulerian circuit over pairs of distinct combinations
    unused = {c: [d for d in combos if d != c] for c in combos}
    for successors in unused.values():
        rng.shuffle(successors)

    stack = [combos[0]]
    tour = []
    while stack:
        current = stack[-1]
        if unused[current]:
            # follow an unused transition
            stack.append(unused[current].pop())
        else:
            # dead end
            # -> move the combination to the tour and backtrack
            tour.append(stack.pop())
    return tour[::-1]


def sequence_tests(
    spec: CircuitSpec, 
    budget: int | None = None,
    seed: int | None = None
) -> list[TestCase]:
    rng = random.Random(seed)
    tour = transition_tour(all_combinations(spec), rng)

    if budget is not None:
        tour = tour[:budget]
    return [TestCase(tour)]