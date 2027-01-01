"""An octagonal plate (r = 15 um) over a 40 x 40 um plate, oxide. Metal of 0.5 um as two sheets, and of 4 nm as one sheet.
A single sheet lies on the upper face of its metal, so the sheets are film + 4 nm apart: the reference counts that."""
from common import *

rows = []
for thickness, sheets in ((0.5, 2), (0.004, 1)):
    for slabs, low_top in (([300], 150), ([5, 10], 5)):
        for mesh in ((2, 6), (1, 3), (0.5, 1.5), (0.3, 1.5), (0.3, 0.9), (0.2, 0.6)):
            film = 0.02
            chip = Structure([Slab(t * um, 4.1) for t in slabs])
            chip.add_metal("low", (low_top - thickness) * um, thickness * um, SIGMA, sheets=sheets)
            chip.add_metal("high", (low_top + film) * um, thickness * um, SIGMA, sheets=sheets)
            plate = octagon(15)
            chip.add_polygon("low", box(-20, -20, 20, 20))
            chip.add_polygon("high", metres(plate))
            chip.add_port("P1", "high", "low", line=((15 * um, -1.5 * um), (15 * um, 1.5 * um)))
            C, more = capacitance(chip, *mesh)
            distance = film + (thickness if sheets == 1 else 0)
            reference = 4.1 * EPS0 * um * plate.area / distance * 1e15
            rows.append({"metal_um": thickness, "sheets": sheets, "slabs_um": "+".join(map(str, slabs)),
                         "edge_um": mesh[0], "cell_um": mesh[1], "C_fF": round(C, 2), "eps_A_over_h_fF": round(reference, 2),
                         "difference_percent": round(100 * (C / reference - 1), 2), **more})
write("octagon", rows)
