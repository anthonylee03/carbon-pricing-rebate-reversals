import runpy
import sys
from pathlib import Path

import numpy as np
import pytest

src = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(src))
from common import CFG, TABLES, read, sample, validate, quantiles
from model import cells, metrics, simulate, fixed_budget, emissions, DESIGNS

d = sample()
w = d["weight"]


@pytest.mark.parametrize("price", CFG["prices"])
def test_budget(price):
    for budget in (None, fixed_budget(d)):
        cost, refunds, _ = simulate(d, price, .82, budget=budget)
        target = np.sum(w*cost)/.82 if budget is None else budget
        for rebate in refunds:
            assert np.sum(w*rebate) == pytest.approx(target, rel=1e-12)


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
        rows = [r for r in read(TABLES/"cells.csv") if float(r["price"]) == p and r["design"] == "full"]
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
    assert len(draws) == CFG["draws"]*len(CFG["prices"])*len(DESIGNS)
    for r in read(TABLES/"sensitivity.csv"):
        values = [float(x[r["metric"]]) for x in draws if x["price"]==r["price"] and x["design"]==r["design"]]
        np.testing.assert_allclose(np.quantile(values,[.05,.5,.95]),
                                   [float(r[k]) for k in ("p05","median","p95")])


def pair(tons):
    return dict(weight=np.ones(2), income=np.array([10000.,20000.]),
                household_size=np.ones(2), region_type=np.array(["대도시"]*2),
                heating_fuel_share=np.zeros(2), commute_fuel_share=np.zeros(2),
                emission_intensity=np.array(tons), income_quintile=np.array([1,5]))


def test_equal_tonnes_inverse_income():
    # EUR 400 each minus a flat EUR 200, divided by the two incomes.
    _, _, net = simulate(pair([4.,4.]), 100, budget=400.)
    np.testing.assert_allclose(net[0], [2., 1.])


def test_closed_form_targeting():
    # EUR 400 collected, A = 200 each, B = 300 and 100.
    tiny = pair([2.5,1.5])
    cost, _, net = simulate(tiny, 100)
    np.testing.assert_allclose(net, [[.5,-.25],[-.5,.25]])
    m = metrics(tiny, cost, net, slice(None))
    assert m["benefit_to_loss"] == m["loss_to_benefit"] == .5


def test_boundary_denominator():
    tiny = pair([2.,2.])
    tiny["weight"] = np.array([1.,3.])
    m = metrics(tiny, np.ones(2), np.array([[.1,-1.],[-1.,1.]]), slice(None))
    assert m["retained_share"] == .75
    assert m["filtered_benefit_to_loss"] == m["filtered_rate"] == 1.


def test_demand():
    np.testing.assert_allclose(emissions(d,0),d["emission_intensity"])
    np.testing.assert_allclose(emissions(d,150,heating=0,commute=0),d["emission_intensity"])
    assert np.all(np.diff([emissions(d,p) for p in CFG["prices"]],axis=0)<0)


def test_design_contrast():
    rows = read(TABLES/"national.csv")
    fixed = [r for r in rows if r["design"]=="fixed"]
    np.testing.assert_allclose([float(r["budget_eur"]) for r in fixed], fixed_budget(d))
    for design in DESIGNS:
        assert len({r["reversal_rate"] for r in rows if r["design"]==design}) > 1
    for r in read(TABLES/"changes.csv"):
        assert (float(r["p50_pp"]) > 0) == (r["direction"]=="benefit_to_loss")


def test_funding_rules_match_at_baseline_reference_price():
    price = CFG["fixed_reference_price"]
    cost, full_refunds, full_net = simulate(d, price)
    _, fixed_refunds, fixed_net = simulate(d, price, budget=fixed_budget(d))
    np.testing.assert_allclose(fixed_refunds, full_refunds, rtol=1e-12)
    np.testing.assert_allclose(fixed_net, full_net, atol=1e-12)
    full = metrics(d, cost, full_net, slice(None))
    fixed = metrics(d, cost, fixed_net, slice(None))
    assert fixed == pytest.approx(full, abs=1e-12)
