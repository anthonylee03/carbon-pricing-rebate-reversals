import runpy
import sys
from pathlib import Path

import numpy as np
import pytest

src = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(src))
from common import CFG, TABLES, read, sample, validate, quantiles
from model import cells, metrics, simulate

d = sample()
w = d["weight"]


@pytest.mark.parametrize("price", CFG["prices"])
def test_budget(price):
    for fraction in (1, .73):
        cost, refunds, _ = simulate(d, price, .82, fraction)
        for rebate in refunds:
            assert np.sum(w*rebate) == pytest.approx(fraction*np.sum(w*cost), rel=1e-12)


def test_seed():
    fresh = runpy.run_path(str(src/"01_make_sample.py"))["generate"](CFG["seed"])
    for k in d:
        np.testing.assert_array_equal(d[k], fresh[k])


def test_rates():
    for file in ["cells.csv", "national.csv", "draws.csv"]:
        for r in read(TABLES/file):
            a, b = float(r["benefit_to_loss"]), float(r["loss_to_benefit"])
            assert 0 <= a <= a+b <= 1
            assert float(r["B_loss_rate"]) - float(r["A_loss_rate"]) == pytest.approx(a-b)


def test_weights():
    groups = list(cells(d))
    assert len(groups) == 15
    assert sum(w[m].sum() for _,_,m in groups) == pytest.approx(w.sum())
    for p in CFG["prices"]:
        rows = [r for r in read(TABLES/"cells.csv") if float(r["price"]) == p]
        assert sum(float(r["weight_sum"]) for r in rows) == pytest.approx(w.sum())


def test_cost():
    costs = [np.average(simulate(d,p)[0], weights=w) for p in CFG["prices"]]
    assert np.all(np.diff(costs)>0)


def test_direction_and_ties():
    tiny = dict(weight=np.array([2.,3.,5.]), income_quintile=np.ones(3))
    m = metrics(tiny, np.ones(3), np.array([[-1,1,0],[1,-1,1]]), slice(None))
    assert m["benefit_to_loss"] == .2
    assert m["loss_to_benefit"] == .3
    assert quantiles(np.array([1,8,10]), np.array([8,1,1]), .5) == 1


def test_exposure():
    for k in ("heating_fuel_share","commute_fuel_share"):
        for grouping in ("region_type", "income_quintile"):
            levels = ["대도시","중소도시","농어촌"] if grouping=="region_type" else range(5,0,-1)
            means = [np.average(d[k], weights=w*(d[grouping]==x)) for x in levels]
            assert np.all(np.diff(means)>0)
        assert all(d[k][m].std()>.005 for _,_,m in cells(d))


def test_missing_value():
    bad = d["income"].copy()
    bad[0] = np.nan
    with pytest.raises(ValueError):
        validate(dict(d, income=bad))


def test_paired_intervals():
    draws = read(TABLES/"draws.csv")
    assert len(draws) == CFG["draws"]*len(CFG["prices"])
    for r in read(TABLES/"sensitivity.csv"):
        values = [float(x[r["metric"]]) for x in draws if x["price"]==r["price"]]
        np.testing.assert_allclose(np.quantile(values,[.05,.5,.95]),
                                   [float(r[k]) for k in ("p05","median","p95")])
