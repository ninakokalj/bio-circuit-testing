from biotest.model import Gene, Regulation, Circuit
from biotest.spec import CircuitSpec

# ================
# NOT CIRCUIT
# ================

NOT_CIRCUIT = Circuit(
    name="not_gate",
    genes=[Gene("Y", alpha=100, delta=1)],
    regulations=[Regulation("A", "Y", "repression", K=10, n=2)],
    inputs=["A"],
    outputs=["Y"],
)

NOT_SPEC = CircuitSpec(
    name="not_gate",
    inputs=["A"],
    outputs=["Y"],
    truth_table={
        (0,): (1,),
        (1,): (0,),
    },
)


# ================
# AND CIRCUIT
# ================

AND_CIRCUIT = Circuit(
    name="and_gate",
    genes=[Gene("Y", alpha=100, delta=1, logic="and")],
    regulations=[
        Regulation("A", "Y", "activation", K=10, n=2),
        Regulation("B", "Y", "activation", K=10, n=2),
    ],
    inputs=["A", "B"],
    outputs=["Y"],
)

AND_SPEC = CircuitSpec(
    name="and_gate",
    inputs=["A", "B"],
    outputs=["Y"],
    truth_table={
        (0, 0): (0,),
        (0, 1): (0,),
        (1, 0): (0,),
        (1, 1): (1,),
    },
)


# ================
# XOR CIRCUIT
# ================

XOR_CIRCUIT = Circuit(
    name="xor_gate",
    genes=[
        Gene("X1", alpha=100, delta=1, logic="and"),
        Gene("X2", alpha=100, delta=1, logic="and"),
        Gene("Y", alpha=100, delta=1, logic="or"),
    ],
    regulations=[
        # X1 = A AND NOT B
        Regulation("A", "X1", "activation", K=10, n=2),
        Regulation("B", "X1", "repression", K=10, n=2),
        # X2 = NOT A AND B
        Regulation("A", "X2", "repression", K=10, n=2),
        Regulation("B", "X2", "activation", K=10, n=2),
        # Y = X1 OR X2
        Regulation("X1", "Y", "activation", K=10, n=2),
        Regulation("X2", "Y", "activation", K=10, n=2),
    ],
    inputs=["A", "B"],
    outputs=["Y"],
)

XOR_SPEC = CircuitSpec(
    name="xor_gate",
    inputs=["A", "B"],
    outputs=["Y"],
    truth_table={
        (0, 0): (0,),
        (0, 1): (1,),
        (1, 0): (1,),
        (1, 1): (0,),
    },
)


# ===================
# HALF ADDER CIRCUIT
# ===================

HALF_ADDER_CIRCUIT = Circuit(
    name="half_adder",
    genes=[
        Gene("X1", alpha=100, delta=1, logic="and"),
        Gene("X2", alpha=100, delta=1, logic="and"),
        Gene("S", alpha=100, delta=1, logic="or"),
        Gene("C", alpha=100, delta=1, logic="and"),
    ],
    regulations=[
        # sum: S = A XOR B
        Regulation("A", "X1", "activation", K=10, n=2),
        Regulation("B", "X1", "repression", K=10, n=2),
        Regulation("A", "X2", "repression", K=10, n=2),
        Regulation("B", "X2", "activation", K=10, n=2),
        Regulation("X1", "S", "activation", K=10, n=2),
        Regulation("X2", "S", "activation", K=10, n=2),
        # carry: C = A AND B
        Regulation("A", "C", "activation", K=10, n=2),
        Regulation("B", "C", "activation", K=10, n=2),
    ],
    inputs=["A", "B"],
    outputs=["S", "C"],
)

HALF_ADDER_SPEC = CircuitSpec(
    name="half_adder",
    inputs=["A", "B"],
    outputs=["S", "C"],
    truth_table={
        (0, 0): (0, 0),
        (0, 1): (1, 0),
        (1, 0): (1, 0),
        (1, 1): (0, 1),
    },
)


# ===================
# FULL ADDER CIRCUIT
# ===================

FULL_ADDER_CIRCUIT = Circuit(
    name="full_adder",
    genes=[
        Gene("X1", alpha=100, delta=1, logic="and"),
        Gene("X2", alpha=100, delta=1, logic="and"),
        Gene("P", alpha=100, delta=1, logic="or"),
        Gene("X3", alpha=100, delta=1, logic="and"),
        Gene("X4", alpha=100, delta=1, logic="and"),
        Gene("S", alpha=100, delta=1, logic="or"),
        Gene("G", alpha=100, delta=1, logic="and"),
        Gene("H", alpha=100, delta=1, logic="and"),
        Gene("Cout", alpha=100, delta=1, logic="or"),
    ],
    regulations=[
        # P = A XOR B
        Regulation("A", "X1", "activation", K=10, n=2),
        Regulation("B", "X1", "repression", K=10, n=2),
        Regulation("A", "X2", "repression", K=10, n=2),
        Regulation("B", "X2", "activation", K=10, n=2),
        Regulation("X1", "P", "activation", K=10, n=2),
        Regulation("X2", "P", "activation", K=10, n=2),
        # S = P XOR Cin
        Regulation("P", "X3", "activation", K=10, n=2),
        Regulation("Cin", "X3", "repression", K=10, n=2),
        Regulation("P", "X4", "repression", K=10, n=2),
        Regulation("Cin", "X4", "activation", K=10, n=2),
        Regulation("X3", "S", "activation", K=10, n=2),
        Regulation("X4", "S", "activation", K=10, n=2),
        # Cout = (A AND B) OR (Cin AND P)
        Regulation("A", "G", "activation", K=10, n=2),
        Regulation("B", "G", "activation", K=10, n=2),
        Regulation("Cin", "H", "activation", K=10, n=2),
        Regulation("P", "H", "activation", K=10, n=2),
        Regulation("G", "Cout", "activation", K=10, n=2),
        Regulation("H", "Cout", "activation", K=10, n=2),
    ],
    inputs=["A", "B", "Cin"],
    outputs=["S", "Cout"],
)

FULL_ADDER_SPEC = CircuitSpec(
    name="full_adder",
    inputs=["A", "B", "Cin"],
    outputs=["S", "Cout"],
    t_settle=20.0,
    truth_table={
        (0, 0, 0): (0, 0),
        (0, 0, 1): (1, 0),
        (0, 1, 0): (1, 0),
        (0, 1, 1): (0, 1),
        (1, 0, 0): (1, 0),
        (1, 0, 1): (0, 1),
        (1, 1, 0): (0, 1),
        (1, 1, 1): (1, 1),
    },
)