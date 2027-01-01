"""Does C depend on the height of the plates above the lower face of the oxide (air below)? It should hardly: the lower
plate shields the film. 300 um of oxide, metal 0.5 um as two sheets, lower plate 40 x 40 um, upper plate a square of 30 um or an
octagon, r = 15 um. Edge fields are not in the reference eps A / h; they add about 1 % at 20 nm and 3 to 4 % at 100 nm."""
from common import *

rows = []
for film in (0.02, 0.1):
    for shape, plate in (("square", shapely.box(-15, -15, 15, 15)), ("octagon", octagon(15))):
        for height in (5, 20, 50, 150):
            for mesh in ((2, 6), (1, 3), (0.5, 1.5)):
                chip = Structure([Slab(300 * um, 4.1)])
                chip.add_metal("low", (height - 0.5) * um, 0.5 * um, SIGMA, sheets=2)
                chip.add_metal("high", (height + film) * um, 0.5 * um, SIGMA, sheets=2)
                chip.add_polygon("low", box(-20, -20, 20, 20))
                chip.add_polygon("high", metres(plate))
                chip.add_port("P1", "high", "low", line=((15 * um, -1.5 * um), (15 * um, 1.5 * um)))
                C, more = capacitance(chip, *mesh)
                reference = 4.1 * EPS0 * um * plate.area / film * 1e15
                rows.append({"film_um": film, "plate": shape, "height_um": height, "edge_um": mesh[0], "cell_um": mesh[1],
                             "C_fF": round(C, 2), "eps_A_over_h_fF": round(reference, 2),
                             "difference_percent": round(100 * (C / reference - 1), 2), **more})
write("height_in_oxide", rows)
