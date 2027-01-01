# Thin films between two metals: comparison for pull request #16

Scripts, data and results behind the comment in https://github.com/erdarnel/mom25d/pull/16. They compare the capacitance
that the chip solver (`mom25d.skeleton`) gives for two plates with a thin film between them.

| Label in `results/` | Version |
|---|---|
| `f08d488_no_fix` | erdarnel/mom25d f08d488, before any change for thin films |
| `36d820c_this_pr` | the branch of pull request #16: both plates get the same cells where they overlap |
| `abadec5_main` | erdarnel/mom25d main (0.3.1): each outline becomes a line in the mesh of the other metal, sheets next to a film are widened less; for films thinner than `FILM = 1/16` of `cell` |
| `abadec5_main_limit_0.5um` | the same code with `structure.FILM = 0.5 um / cell`, so the limit is a fixed distance |

## To run it

With the packages that `mom25d[chip]` needs. Each script takes the label for its result file:

```bash
git clone https://github.com/erdarnel/mom25d && cd mom25d
git checkout abadec5                 # or f08d488; for the pull request: git fetch origin pull/16/head && git checkout 36d820c
export PYTHONPATH=$PWD/Engine        # Windows: set PYTHONPATH=%CD%\Engine
cd <this folder>
for s in plates film_permittivity octagon height_in_oxide rfmim; do python scripts/$s.py abadec5_main; done
python scripts/rfmim.py abadec5_main_limit_0.5um --limit 0.5      # with the fixed limit
python scripts/table.py              # the full tables of all four versions
```

All five scripts take about 5 minutes for one version. The results here are from Python 3.13 on Windows.

| File | Content |
|---|---|
| `scripts/common.py` | command line, mesh and solution, capacitance |
| `scripts/plates.py` | rectangular plates in oxide, 156 cases |
| `scripts/film_permittivity.py` | 30 x 20 um plates, film with a permittivity of its own, 40 cases |
| `scripts/octagon.py`, `height_in_oxide.py` | octagon and square with a film of 20 nm (and 100 nm), at several heights in the oxide |
| `scripts/rfmim.py` | RF MIM capacitor with feed lines and vias, 1 to 100 GHz, two ports |
| `scripts/reference_panels.py`, `reference_layers.py` | the 2-D references |
| `data/rfmim_30x15.json`, `rfmim_30x15_palace.s2p` | its geometry, and the result of the 3-D FEM solver Palace |
| `results/*.csv`, `*.npz` | one line per case with C, reference, unknowns, estimated error and warnings; S-parameters of the RF MIM |

**References.** Plates: area term plus edge charge. The edge charge is from a 2-D calculation of two thick bars (constant
charge on graded panels), which agrees with the reference values of `test_plate_capacitor`. Film with its own permittivity: 2-D finite
volumes on a graded grid. Octagon and `height_in_oxide`: only the area term; edge fields add about 1 % at 20 nm and 3 to
4 % at 100 nm.

**Accuracy of the solution.** The scripts use `sweep()` with `accuracy=1e-4` (RF MIM: 1e-3), not `solve()` with the
default tolerance. In plain oxide that makes no difference. For a film with a permittivity of 16.87 it does, and with
abadec5 also for the RF MIM at `edge` 0.5 um: 632 fF with `solve()`, 688 fF with `sweep()`.

## Results

`cell` is always 3 x `edge`, and `largest` 20 um, unless a table says otherwise. Errors in % of the reference.

### 1. Plates in oxide

10 x 10 and 30 x 15 um, lower plate 0.6 or 5 um larger, metal 0.49 / 0.15 um or 1 / 1 um.

| Film | `edge` | no fix | this PR | main | main, limit 0.5 um |
|---|---|---|---|---|---|
| 24, 40, 100 nm | 2 um | -78.8 to -5.6 | -8.4 to +6.7 | -0.6 to +2.0 | -0.6 to +2.0 |
| | 1 um | -61.9 to +1.6 | -3.5 to +6.8 | -0.3 to +2.2 | -0.3 to +2.2 |
| | 0.5 um | -52.4 to +4.7 | -0.2 to +7.4 | **-34.5** to +2.3 | 0.0 to +2.3 |
| 0.2, 0.4 um | 2 um | -43.4 to +3.0 | -3.1 to +6.3 | **-28.2** to -0.1 | -3.0 to -0.1 |
| | 1 um | -22.0 to +4.9 | -2.3 to +6.5 | **-22.6** to +0.3 | -1.3 to +0.9 |
| | 0.5 um | -22.1 to +5.8 | -0.9 to +6.6 | **-22.6** to +1.1 | -0.5 to +1.3 |
| 0.8 um | 2 um | -15.3 to +2.6 | -15.3 to +2.6 | -15.3 to -1.1 | -15.3 to -1.1 |

- Where the change of main is active, it is the better one: this PR doesn't change the widening, and is up to 7 % too high for
  small plates of 1 um metal.
- The bold values are films above `cell / 16`. The limit moves with the mesh, so a finer mesh switches the change off:
  a film of 100 nm is solved well with `edge` 1 um and is up to 34 % low with 0.5 um, without a warning.
- At 0.8 um, the coarsest mesh still gives up to 15 % too little with every version.

### 2. Film with a permittivity of its own

30 x 20 um, metal 0.5 um, oxide above and below; `edge` 2, 1, 0.5 and 0.3 um, lower plate 0.6 or 5 um larger.

| Film | eps_r | no fix | this PR | main | main, limit 0.5 um |
|---|---|---|---|---|---|
| 100 nm | 4.1 | -31.2 to +0.9 | -0.1 to +0.8 | -10.0 to -0.4 | -1.3 to +0.2 |
| 100 nm | 7 | -39.7 to +1.8 | +0.3 to +1.1 | -12.6 to +0.5 | -1.0 to +0.8 |
| 100 nm | 16.87 | -54.0 to +9.4 | -0.5 to +1.7 | -10.4 to +7.1 | +0.8 to +3.2 |
| 40 nm | 7 | -59.1 to +4.4 | -0.5 to +1.2 | -1.8 to +3.5 | the same as main |
| 40 nm | 16.87 | -73.4 to +110.6 | -7.5 to +12.0 | +3.0 to +41.2 | the same as main |

In the last row the estimated error of S is also large with main, up to 4e-2, and the solver warns in seven of the eight
cases.

### 3. Octagon over a larger plate, film 20 nm

Octagon (r = 15 um) or square (30 um) over 40 x 40 um, metal 0.5 um. "Height" is the distance of the film from the lower face of
the oxide, with air below. Difference to eps A / h:

| Plate | Height | `edge` | this PR | main |
|---|---|---|---|---|
| octagon | 5 um | 2 / 1 / 0.5 um | -0.7 / 0.0 / +0.9 | **-6.0 / -5.4 / -2.6** |
| octagon | 20 um | 2 / 1 / 0.5 um | -0.7 / 0.0 / +0.9 | +0.8 / +1.2 / +1.3 |
| square | 5 um | 2 / 1 / 0.5 um | -0.6 / 0.0 / +0.9 | +1.4 / +1.4 / +0.7 |
| square | 20 um | 2 / 1 / 0.5 um | -0.6 / 0.0 / +0.9 | +0.8 / +1.1 / +1.1 |

The height should hardly matter. The estimated error of S is below 3e-5 for the octagon, and there is no warning. We did not
find the reason. At 5 um a finer mesh doesn't cure it: -9.1 % with `edge` 0.3, `cell` 0.9 um (`octagon.py`).

### 4. RF MIM capacitor

30 x 15 um with feed lines and vias. C of the series branch at 1 GHz, and the largest difference of any S-parameter to
Palace from 5 to 60 GHz:

| `edge` | no fix | this PR | main |
|---|---|---|---|
| 2 um | 444.0 fF, 0.183 | 681.8 fF, 0.025 | 685.7 fF, 0.024 |
| 1 um | 551.8 fF, 0.091 | 682.2 fF, 0.025 | 680.1 fF, 0.026 |
| 0.5 um | 614.7 fF, 0.056 | 682.4 fF, 0.024 | 688.3 fF, 0.022 |
| 0.3 um | 579.5 fF, 0.075 | 681.4 fF, 0.025 | 676.9 fF, 0.027 |

Main needs fewer unknowns: 12473 and not 17913 at 0.3 um. The film is 24.3 nm of oxide here, in the Palace model 100 nm with a
permittivity of 16.87 (the same capacitance per area).

## Not checked

- Models without a thin film, with 0.3.1.
- What a fixed limit costs in time and memory in larger layouts.
- The two changes together: the same cells in both plates, and the smaller widening of main.
