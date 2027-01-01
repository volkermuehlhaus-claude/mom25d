"""What the scripts share: the command line, the capacitance of a one-port, the table file.

Every script takes   <label> [--limit 0.5]
label names the result file. --limit sets structure.FILM = limit / cell before each mesh, so that the limit of the
author's fix is a fixed distance in um (only for a mom25d that has that constant, 0.3.1 or later).
The mom25d that is used is the one that Python finds: an installed one, or the one in PYTHONPATH.
"""
import argparse, csv, os, warnings
import numpy as np
import shapely
import mom25d
import mom25d.skeleton.structure as structure
from mom25d.skeleton import Slab, Structure

um, EPS0, SIGMA = 1e-6, 8.8541878128e-12, 3.0e7
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
parser = argparse.ArgumentParser()
parser.add_argument("label")
parser.add_argument("--limit", type=float, help="fixed limit in um in place of cell / 16")
options = parser.parse_args()
if options.limit and not hasattr(structure, "FILM"):
    parser.error("this mom25d has no structure.FILM")


def box(x0, y0, x1, y1):
    return shapely.box(x0 * um, y0 * um, x1 * um, y1 * um)


def metres(shape):
    return shapely.affinity.scale(shape, um, um, origin=(0, 0))


def octagon(r, x=0.0, y=0.0):
    c = r * np.tan(np.pi / 8)
    return shapely.Polygon([(x + a, y + b) for a, b in ((-c, -r), (c, -r), (r, -c), (r, c), (c, r), (-c, r), (-r, c), (-r, -c))])


def solve(chip, freqs, edge, cell, largest=20.0, accuracy=1e-4):
    """S (frequencies, ports, ports), and the columns unknowns, estimated error and warnings of the table. Sizes in um.
    With sweep() and not solve(): it tightens the tolerance until the estimated error of S is below `accuracy`. Films of
    high permittivity need that: with the default tolerance C was wrong by tens of percent in some cases."""
    if options.limit:
        structure.FILM = options.limit / cell
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        mesh = chip.mesh(edge=edge * um, cell=cell * um, largest=largest * um)
        result = chip.solver(mesh=mesh).sweep(np.asarray(freqs, float), accuracy=accuracy)
    return np.asarray(result.S), {"unknowns": int(mesh.n_unknowns), "estimated_error_S": f"{np.max(result.error):.1e}",
                                  "warnings": " / ".join(sorted({str(w.message)[:200] for w in caught}))}


def capacitance(chip, *mesh):
    """C in fF of a one-port at 1 GHz, and the columns of solve()."""
    S, more = solve(chip, [1e9], *mesh)
    return ((1 - S[0]) / (1 + S[0])).sum().imag / 50 / (2 * np.pi * 1e9) * 1e15, more


def write(name, rows):
    path = os.path.join(RESULTS, f"{name}_{options.label}.csv")
    with open(path, "w", newline="") as f:
        table = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        table.writeheader(); table.writerows(rows)
    print(f"{os.path.basename(path)}: {len(rows)} cases")
