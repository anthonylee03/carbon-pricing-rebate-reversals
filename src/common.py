import csv
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config/params.yaml").read_text(encoding="utf8"))
SAMPLE = ROOT / "data/synthetic/household_burden_demo.csv"
TABLES = ROOT / "outputs/tables"
FIGS = ROOT / "outputs/figures"
NOTE = "Synthetic demo data for pipeline verification (not empirical policy estimates)"
REGIONS = ["대도시", "중소도시", "농어촌"]


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = iter(rows)
    first = next(rows)
    with path.open("w", encoding="utf8", newline="") as stream:
        stream.write("# " + NOTE + "\n")
        writer = csv.DictWriter(stream, first.keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(rows)


def read(path):
    with path.open(encoding="utf8", newline="") as stream:
        if next(stream).strip() != "# " + NOTE:
            raise ValueError("Missing synthetic data label")
        return list(csv.DictReader(stream))


def sample():
    rows = read(SAMPLE)
    d = {k: np.array([r[k] for r in rows], dtype=str if k == "region_type" else float)
         for k in rows[0]}
    validate(d)
    return d


def validate(d):
    bounds = dict(household_id=(1, CFG["n"]), income=(1, 1e9), income_quintile=(1, 5),
                  household_size=(1, 5), heating_fuel_share=(0, .25),
                  commute_fuel_share=(0, .25), car_dependence=(0, 1),
                  emission_intensity=(0.01, 1e5), weight=(.5, 1.5))
    if set(d) != set(bounds) | {"region_type"} or set(d["region_type"]) != set(REGIONS):
        raise ValueError("Invalid columns or regions")
    if not np.array_equal(np.sort(d["household_id"]), np.arange(1, CFG["n"] + 1)):
        raise ValueError("Invalid or duplicate IDs")
    for k, (lo, hi) in bounds.items():
        if len(d[k]) != CFG["n"] or not np.all((d[k] >= lo) & (d[k] <= hi)):
            raise ValueError(f"Missing or out of range: {k}")
    for k in ("household_size", "income_quintile"):
        if np.any(d[k] % 1):
            raise ValueError(k)


def quantiles(x, w, probabilities):
    order = np.argsort(x)
    cum = np.cumsum(w[order])
    return x[order[np.searchsorted(cum, np.asarray(probabilities) * cum[-1])]]
