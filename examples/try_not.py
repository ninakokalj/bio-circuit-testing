import tellurium as te
import matplotlib.pyplot as plt

from biotest.model import Gene, Regulation, Circuit

not_gate = Circuit(
    name="not_gate",
    genes=[Gene("Y", alpha=100, delta=1)],
    regulations=[Regulation("A", "Y", "repression", K=10, n=2)],
    inputs=["A"],
    outputs=["Y"],
)

# print(not_gate.to_antimony())

r = te.loada(not_gate.to_antimony())

for a in [0, 100]:
    r.reset()
    r["A"] = a
    result = r.simulate(0, 20, 200, ["time", "Y"])
    print(f"A = {a}: Y at the end = {result[-1, 1]:.2f}")
    plt.plot(result[:, 0], result[:, 1], label=f"A = {a}")

plt.xlabel("time")
plt.ylabel("concentration Y")
plt.legend()
plt.show()