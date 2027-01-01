"""RF MIM capacitor 30 x 15 um with feed lines and vias (data/rfmim_30x15.json, lengths in m), 1 to 100 GHz, four meshes.
C and R of the series branch of the pi model, and the distance of S to the Palace result (data/rfmim_30x15_palace.s2p).
The Palace model has the same layout with the film as a layer of 100 nm and eps_r 16.87 under the plate; here it is
24.3 nm of oxide, the same capacitance per area."""
import json
from common import *

HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, "..", "data", "rfmim_30x15.json")))
freqs = np.arange(1, 101) * 1e9


def model():
    chip = Structure([Slab(s["thickness"], s["eps_r"], s["tand"], s["sigma"]) for s in data["slabs"]], bottom="air")
    for m in data["metals"]:
        chip.add_metal(m["name"], m["z"], m["thickness"], m["sigma"], sheets=data["sheets"][m["name"]])
    for v in data["vias"]:
        chip.add_via_layer(name=v["name"], lower=v["lower"], upper=v["upper"], sigma=v["sigma"])
    for layer in data["metals"] + data["vias"]:
        for p in layer["polygons"]:
            chip.add_polygon(layer["name"], shapely.Polygon(p["outer"], p["holes"]))
    for p in data["ports"]:
        chip.add_port(f"P{p['number']}", p["plus"], p["minus"], line=p["line"], z_ref=p["z0"])
    return chip


def palace():
    values = np.array([line.split("!")[0].split() for line in open(os.path.join(HERE, "..", "data", "rfmim_30x15_palace.s2p"))
                       if line.strip() and line[0] not in "!#"], float)      # GHz, dB, degrees
    s = 10 ** (values[:, 1::2] / 20) * np.exp(1j * np.radians(values[:, 2::2]))
    return values[:, 0] * 1e9, s.reshape(-1, 2, 2).transpose(0, 2, 1)


def series(S):
    Y = (np.eye(2) - S) @ np.linalg.inv(np.eye(2) + S) / 50
    return -1 / Y[1, 0]


f_ref, S_ref = palace()
rows = []
for edge in (2.0, 1.0, 0.5, 0.3):
    S, more = solve(model(), freqs, edge, 3 * edge, accuracy=1e-3)
    np.savez(os.path.join(RESULTS, f"rfmim_{options.label}_edge_{edge}.npz"), f=freqs, S=S)
    far = [abs(S[abs(freqs - f).argmin()] - s).max() for f, s in zip(f_ref, S_ref) if 5e9 <= f <= 60e9]
    for GHz in (1, 10, 30):
        z = series(S[GHz - 1])
        rows.append({"edge_um": edge, "cell_um": round(3 * edge, 2), "f_GHz": GHz, "C_fF": round(-1e15 / (2 * np.pi * GHz * 1e9 * z.imag), 2),
                     "R_ohm": round(z.real, 4), "largest_dS_to_Palace_5_to_60_GHz": round(max(far), 4), **more})
write("rfmim", rows)
