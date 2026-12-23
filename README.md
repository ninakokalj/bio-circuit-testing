# Testno ogrodje za biološka vezja

Avtomatizirano testiranje modelov genskih regulatornih omrežij: referenčna vezja,
simulacija v Telluriumu, generatorji testnih primerov, preverjanje izhodov in
merjenje pokritosti testov.

## Namestitev

```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Preizkus namestitve in celotnega ogrodja:

```
python -m pytest tests/ -q
```

## Struktura

```
biotest/
    model.py        Gene, Regulation, Circuit in pretvorba v Antimony
    spec.py         CircuitSpec: pravilnostna tabela, pragovi, časovno okno
    circuits.py     referenčna vezja in njihove specifikacije
    simulate.py     nalaganje modela in simulacija zaporedja vhodov
    oracle.py       branje izhoda kot 0/1 in primerjava s specifikacijo
    suite.py        run_suite: požene nabor testov nad enim modelom
    generators.py   štirje generatorji testnih primerov
    coverage.py     pokritost kombinacij in prehodov
tests/              pytest testi za vse našteto
examples/           preprosti primeri uporabe posameznih modulov
```

Primere iz `examples/` poženeš iz korena projekta kot modul, npr.
`python -m examples.try_not`.

## Najkrajši primer

```python
import copy

from biotest.circuits import XOR_CIRCUIT, XOR_SPEC
from biotest.generators import exhaustive_tests
from biotest.suite import run_suite

# mutant: ena regulacija obrnjena
mutant = copy.deepcopy(XOR_CIRCUIT)
mutant.regulations[0].type = "repression"

result = run_suite(mutant, XOR_SPEC, exhaustive_tests(XOR_SPEC))

if not result.sim_ok:
    print("neveljaven mutant:", result.error)
else:
    print("zaznan:", not result.all_passed)
```

## Kaj vrne run_suite

Objekt `SuiteResult`:

| Polje | Pomen |
|---|---|
| `all_passed` | `True`, če so prestali vsi segmenti. Mutant je zaznan, kadar je to `False`. |
| `sim_ok` | `False`, kadar se model ni dal naložiti ali simulirati. |
| `error` | Opis napake, kadar je `sim_ok` enak `False`, sicer `None`. |
| `checks` | Tabela (pandas) z eno vrstico na preverjeni segment. |
| `load_time` | Čas nalaganja modela v sekundah. |
| `sim_time` | Čas vseh simulacij v sekundah, brez nalaganja. |
| `n_segments` | Število segmentov v naboru, torej porabljeni proračun. |

Stolpci tabele `checks`:

| Stolpec | Pomen |
|---|---|
| `test` | Zaporedna številka testnega primera. |
| `segment` | Zaporedna številka segmenta znotraj testa. |
| `inputs` | Vhodna kombinacija, npr. `(1, 0)`. |
| `expected` | Pričakovani izhodi iz pravilnostne tabele. |
| `observed` | Izmerjeni izhodi: 0, 1 ali -1 za nedefinirano (med pragovoma). |
| `passed` | Ali se `observed` ujema z `expected`. |
| `settle_times` | Čas od začetka segmenta, po katerem izhod ostane na pravi strani praga, ali `None`. |

Stolpec `settle_times` je namenjen analizi nezaznanih mutantov. Mutant, ki prestane
teste in ima podobne čase kot original, kaže na robustno vezje. Mutant, ki prestane
teste, a ima bistveno drugačne čase, kaže na to, da ga testi niso ujeli.

## Referenčna vezja

Vsa so v `biotest/circuits.py` kot pari konstant, npr. `XOR_CIRCUIT` in `XOR_SPEC`.

| Vezje | Konstanti | Geni | Regulacije | Vhodi | Izhodi |
|---|---|---:|---:|---:|---|
| Vrata NOT | `NOT_*` | 1 | 1 | 1 | Y |
| Vrata AND | `AND_*` | 1 | 2 | 2 | Y |
| Vrata XOR | `XOR_*` | 3 | 6 | 2 | Y |
| Polovični seštevalnik | `HALF_ADDER_*` | 4 | 8 | 2 | S, C |
| Polni seštevalnik | `FULL_ADDER_*` | 9 | 18 | 3 | S, Cout |

Polni seštevalnik ima daljše časovno okno (`t_settle = 20` namesto 10), ker mora
signal skozi več plasti genov. Dolžina segmenta je zato 25 namesto 15.

## Generatorji testnih primerov

Vsi imajo podpis `gen(spec, budget, seed) -> list[TestCase]`, zato se jih da klicat
v zanki:

```python
from biotest.generators import (exhaustive_tests, random_tests,
                                random_sequence_tests, sequence_tests)

for gen in [exhaustive_tests, random_tests, random_sequence_tests, sequence_tests]:
    tests = gen(XOR_SPEC, budget=13, seed=0)
    result = run_suite(mutant, XOR_SPEC, tests)
```

| Generator | Strategija | Segmenti |
|---|---|---|
| `exhaustive_tests` | Vsaka vhodna kombinacija enkrat, vsak test iz začetnega stanja. | Vedno 2^n, proračun ignorira. |
| `random_tests` | Naključne kombinacije z vračanjem, vsak test iz začetnega stanja. | Točno `budget`. |
| `random_sequence_tests` | En test, naključno zaporedje preklopov. | Točno `budget`. |
| `sequence_tests` | En test, sistematičen obhod vseh prehodov med kombinacijami. | Največ k(k-1)+1, kjer je k = 2^n. |

`budget` se šteje v **segmentih**, ne v testnih primerih. Segment je časovni interval
s konstantnimi vhodi, na koncu katerega se preveri izhod. Pri strategijah z zaporedji
ima en testni primer več segmentov, zato je samo štetje testov neprimerljivo.

Pri istem `seed` generatorji vrnejo enak nabor testov.

## Dogovori

- **Originalov se ne spreminja.** Pred mutacijo se naredi `copy.deepcopy(CIRCUIT)`.
  Konstante v `circuits.py` so skupne vsem poskusom.
- **`sim_ok = False` pomeni neveljaven mutant**, ne zaznanega. Tak model se ni dal
  naložiti ali simulirati, zato v mutation score ne sodi med zaznane. Funkcije v
  takem primeru ne vržejo izjeme, da poskus ne obstane sredi serije.
- **Imena parametrov v Antimony** so sestavljena iz vira in cilja: `K_A_Y`, `n_A_Y`,
  `alpha_Y`, `delta_Y`. Zato dve regulaciji z istim parom (`source`, `target`) nista
  dovoljeni.
- **Specifikacija ni del mutacije.** Mutant ima isto `CircuitSpec` kot original, saj
  je to merilo, po katerem ga ocenjujemo.
- **Čas nalaganja se meri posebej.** `load_time` je pri majhnih vezjih približno
  desetkrat daljši od `sim_time` in je enak za vse strategije.

## Pokritost

```python
from biotest.coverage import combination_coverage, transition_coverage

combination_coverage(XOR_SPEC, tests)   # delež preverjenih vhodnih kombinacij
transition_coverage(XOR_SPEC, tests)    # delež preverjenih prehodov med kombinacijami
```

Obe vrneta število med 0 in 1 in se računata **iz nabora testov, ne iz modela**.
Pokritost je zato enaka za original in za vse mutante, izračun pa ne zahteva
simulacije.

Funkciji `covered_combinations` in `covered_transitions` vrneta množici dejansko
pokritih kombinacij oziroma prehodov. Uporabni sta, kadar te zanima, *kateri*
prehodi niso bili pokriti.

Prehodi se štejejo samo znotraj istega testnega primera. Med dvema testoma se model
ponastavi, zato tam ni pravega preklopa. Iz tega sledi, da imata `exhaustive_tests`
in `random_tests` vedno ničelno pokritost prehodov.

## Odprto (Nina)

- Pomnilna celica (bistabilno stikalo) kot sekvenčno vezje s specifikacijo v obliki
  končnega avtomata. Zahteva pokritost stanj in prehodov namesto pokritosti
  vhodnih kombinacij.
