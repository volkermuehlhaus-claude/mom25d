"""30 x 20 um plates of 0.5 um metal; the film is a layer with a permittivity of its own, oxide above and below."""
from common import *
from reference_layers import capacitance_per_length

rows = []
for film, eps in ((0.1, 4.1), (0.1, 7.0), (0.1, 16.87), (0.04, 7.0), (0.04, 16.87)):
    for margin in (0.6, 5):
        area = eps / 4.1 / film
        e = [(capacitance_per_length(w, film, margin, 0.5, 0.5, eps / 4.1, 1, film / 10, 1.17) - w * area) / 2 for w in (20, 30)]
        reference = 4.1 * EPS0 * um * (600 * area + 60 * e[0] + 40 * e[1]) * 1e15
        for mesh in ((2, 6), (1, 3), (0.5, 1.5), (0.3, 1.5, 2)):
            chip = Structure([Slab(5 * um, 4.1), Slab(film * um, eps), Slab(10 * um, 4.1)])
            chip.add_metal("low", 4.5 * um, 0.5 * um, SIGMA, sheets=2)
            chip.add_metal("high", (5 + film) * um, 0.5 * um, SIGMA, sheets=2)
            chip.add_polygon("low", box(-margin, -margin, 30 + margin, 20 + margin))
            chip.add_polygon("high", box(0, 0, 30, 20))
            chip.add_port("P1", "high", "low", line=((0, 8 * um), (0, 12 * um)))
            C, more = capacitance(chip, *mesh)
            rows.append({"film_um": film, "film_eps_r": eps, "margin_um": margin, "edge_um": mesh[0], "cell_um": mesh[1],
                         "largest_um": mesh[2] if len(mesh) > 2 else 20, "C_fF": round(C, 3), "reference_fF": round(reference, 3),
                         "error_percent": round(100 * (C / reference - 1), 2), **more})
write("film_permittivity", rows)
