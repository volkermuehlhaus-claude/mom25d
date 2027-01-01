"""Plate capacitors in oxide (eps_r 4.1): two sizes, six films, two margins, two metal thicknesses, three meshes."""
from common import *
from reference_panels import edge_charge

MESHES = [(2, 6), (1, 3), (0.5, 1.5)]                       # edge, cell in um
rows = []
for W, H in ((10, 10), (30, 15)):
    for film in (0.0243, 0.04, 0.1, 0.2, 0.4, 0.8):
        for margin in (0.6, 5):
            for low, high in ((0.49, 0.15), (1, 1)):        # thickness of the two metals
                narrow, wide = (edge_charge(w, film, margin, low, high, film / 12, 1.17)[0] for w in (10, 30))
                edge_e = narrow + (wide - narrow) * np.log(H / 10) / np.log(3)
                reference = 4.1 * EPS0 * um * (W * H / film + 2 * (W + H) * edge_e) * 1e15
                fine = [(0.2, 0.6, 1.5)] if film >= 0.2 and W == 10 else []
                for mesh in MESHES + fine:
                    chip = Structure([Slab(300 * um, 4.1)])
                    chip.add_metal("low", (150 - low) * um, low * um, SIGMA, sheets=2)
                    chip.add_metal("high", (150 + film) * um, high * um, SIGMA, sheets=2)
                    chip.add_polygon("low", box(-margin, -margin, W + margin, H + margin))
                    chip.add_polygon("high", box(0, 0, W, H))
                    chip.add_port("P1", "high", "low", line=((0, 0.3 * H * um), (0, 0.7 * H * um)))
                    C, more = capacitance(chip, *mesh)
                    rows.append({"plate_um": f"{W}x{H}", "film_um": film, "margin_um": margin, "t_low_um": low, "t_high_um": high,
                                 "edge_um": mesh[0], "cell_um": mesh[1], "C_fF": round(C, 3), "reference_fF": round(reference, 3),
                                 "error_percent": round(100 * (C / reference - 1), 2), **more})
write("plates", rows)
