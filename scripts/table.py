"""Prints the tables of the README from results/*.csv."""
import csv, os

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
LABELS = ["f08d488_no_fix", "36d820c_this_pr", "abadec5_main", "abadec5_main_limit_0.5um"]


def read(name):
    return [list(csv.DictReader(open(os.path.join(RESULTS, f"{name}_{label}.csv")))) for label in LABELS]


def line(*cells):
    print("| " + " | ".join(map(str, cells)) + " |")


def spread(rows, key):
    values = [float(row[key]) for row in rows]
    return f"{min(values):+.1f} to {max(values):+.1f}"


line("plates: film um", "edge um", "cases", *LABELS)
tables = read("plates")
for films in (("0.0243", "0.04", "0.1"), ("0.2", "0.4"), ("0.8",)):
    for edge in ("2", "1", "0.5", "0.2"):
        picked = [[row for row in rows if row["film_um"] in films and row["edge_um"] == edge] for rows in tables]
        if picked[0]:
            line(", ".join(films), edge, len(picked[0]), *(spread(rows, "error_percent") for rows in picked))

print()
line("plate 10x10, metal 1 um, margin 5: film um", "edge / cell um", "reference fF", *LABELS)
for rows in zip(*tables):
    r = rows[0]
    if (r["plate_um"], r["t_low_um"], r["margin_um"]) == ("10x10", "1", "5") and r["film_um"] in ("0.1", "0.2", "0.4"):
        line(r["film_um"], f"{r['edge_um']} / {r['cell_um']}", r["reference_fF"], *(row["C_fF"] for row in rows))

print()
line("film um", "eps_r", "margin um", "edge um", "reference fF", *(label + ", error % (estimated error of S)" for label in LABELS))
for rows in zip(*read("film_permittivity")):
    r = rows[0]
    line(r["film_um"], r["film_eps_r"], r["margin_um"], r["edge_um"], r["reference_fF"],
         *(f"{row['error_percent']} ({row['estimated_error_S']})" for row in rows))

print()
line("octagon: metal um", "slabs um", "edge / cell um", *LABELS)
for rows in zip(*read("octagon")):
    r = rows[0]
    line(r["metal_um"], r["slabs_um"], f"{r['edge_um']} / {r['cell_um']}", *(row["difference_percent"] for row in rows))

print()
line("RF MIM: edge um", *(label + ": C fF at 1 GHz, largest dS to Palace, unknowns" for label in LABELS))
for rows in zip(*read("rfmim")):
    if rows[0]["f_GHz"] == "1":
        line(rows[0]["edge_um"], *(f"{row['C_fF']}, {row['largest_dS_to_Palace_5_to_60_GHz']}, {row['unknowns']}" for row in rows))

print()
line("height in the oxide: film um", "plate", "height um", "edge um", *(label + ", % (estimated error of S)" for label in LABELS))
for rows in zip(*read("height_in_oxide")):
    r = rows[0]
    line(r["film_um"], r["plate"], r["height_um"], r["edge_um"], *(f"{row['difference_percent']} ({row['estimated_error_S']})" for row in rows))
