import tellurium as te

from biotest.circuits import NOT_CIRCUIT
from biotest.model import Circuit, Gene, Regulation

NOT_ANTIMONY = """model not_gate
  // inputs
  species $A = 0;
  // genes
  species Y = 0.0;
  alpha_Y = 100;
  delta_Y = 1;
  // regulations
  K_A_Y = 10;
  n_A_Y = 2;
  // reactions
  J_prod_Y: -> Y; alpha_Y * (K_A_Y^n_A_Y / (K_A_Y^n_A_Y + A^n_A_Y));
  J_deg_Y: Y -> ; delta_Y * Y;
end"""


def two_regulator_circuit(logic: str) -> Circuit:
    return Circuit(
        name="two_regulators",
        genes=[Gene("Y", alpha=100, delta=1, logic=logic)],
        regulations=[
            Regulation("A", "Y", "activation", K=10, n=2),
            Regulation("B", "Y", "activation", K=10, n=2),
        ],
        inputs=["A", "B"],
        outputs=["Y"],
    )


def production_line(circuit: Circuit, gene: str) -> str:
    prefix = f"J_prod_{gene}: -> {gene}; "
    line = next(l.strip() for l in circuit.to_antimony().splitlines() if l.strip().startswith(prefix))
    return line[len(prefix):].rstrip(";")


def test_not_gate_antimony_is_unchanged():
    assert NOT_CIRCUIT.to_antimony() == NOT_ANTIMONY


def test_inputs_are_boundary_species():
    antimony = two_regulator_circuit("and").to_antimony()
    assert "species $A = 0;" in antimony
    assert "species $B = 0;" in antimony


def test_and_logic_multiplies_hill_terms():
    assert production_line(two_regulator_circuit("and"), "Y") == (
        "alpha_Y * (A^n_A_Y / (K_A_Y^n_A_Y + A^n_A_Y)) * (B^n_B_Y / (K_B_Y^n_B_Y + B^n_B_Y))"
    )


def test_or_logic_uses_complement_product():
    assert production_line(two_regulator_circuit("or"), "Y") == (
        "alpha_Y * (1 - (1 - (A^n_A_Y / (K_A_Y^n_A_Y + A^n_A_Y)))"
        " * (1 - (B^n_B_Y / (K_B_Y^n_B_Y + B^n_B_Y))))"
    )


def test_gene_without_regulators_produces_at_full_rate():
    for logic in ["and", "or"]:
        circuit = Circuit(
            name="free",
            genes=[Gene("Y", alpha=100, delta=1, logic=logic)],
            regulations=[],
            inputs=["A"],
            outputs=["Y"],
        )
        assert production_line(circuit, "Y") == "alpha_Y"


def test_repression_and_activation_differ():
    repressed = Circuit(
        "r", 
        [Gene("Y", 100, 1)],
        [Regulation("A", "Y", "repression", K=10, n=2)], 
        ["A"], 
        ["Y"]
    )
    activated = Circuit(
        "a", 
        [Gene("Y", 100, 1)],
        [Regulation("A", "Y", "activation", K=10, n=2)], 
        ["A"], 
        ["Y"]
    )
    assert production_line(repressed, "Y") == "alpha_Y * (K_A_Y^n_A_Y / (K_A_Y^n_A_Y + A^n_A_Y))"
    assert production_line(activated, "Y") == "alpha_Y * (A^n_A_Y / (K_A_Y^n_A_Y + A^n_A_Y))"


def test_parameter_names_follow_source_and_target():
    antimony = two_regulator_circuit("and").to_antimony()
    for name in ["K_A_Y", "n_A_Y", "K_B_Y", "n_B_Y", "alpha_Y", "delta_Y"]:
        assert f"  {name} = " in antimony


def test_every_gene_has_production_and_degradation():
    circuit = Circuit(
        name="chain",
        genes=[Gene("X", alpha=100, delta=1), Gene("Y", alpha=100, delta=1)],
        regulations=[Regulation("X", "Y", "activation", K=10, n=2)],
        inputs=["A"],
        outputs=["Y"],
    )
    antimony = circuit.to_antimony()
    for gene in ["X", "Y"]:
        assert f"J_prod_{gene}: -> {gene};" in antimony
        assert f"J_deg_{gene}: {gene} -> ; delta_{gene} * {gene};" in antimony


def test_generated_model_loads_in_tellurium():
    for logic in ["and", "or"]:
        te.loada(two_regulator_circuit(logic).to_antimony())