from common import CFG, REGIONS, np, quantiles


EL = CFG["elasticity_assumption"]
DESIGNS = ("full", "fixed")


def emissions(d, price, pass_through=1., heating=EL["heating"], commute=EL["commute"]):
    # Split baseline tonnes in proportion to the generator's three components.
    base = .6 + .35*d["household_size"]
    h = .001*d["income"]*d["heating_fuel_share"]
    t = .001*d["income"]*d["commute_fuel_share"]
    multiplier = 1 + .001*price*pass_through
    response = (base + h*multiplier**heating + t*multiplier**commute)/(base+h+t)
    return d["emission_intensity"] * response


def fixed_budget(d):
    price = CFG["fixed_reference_price"]
    return price * np.sum(d["weight"]*emissions(d, price, CFG["pass_through"]))


def simulate(d, price, pass_through=CFG["pass_through"], *, budget=None, noise=1.,
             heating=EL["heating"], commute=EL["commute"], stress_fraction=1.):
    w = d["weight"]
    receipts = price * emissions(d, price, pass_through, heating, commute) * noise
    cost = receipts * pass_through
    if budget is None:
        budget = np.sum(w*receipts)
    budget *= stress_fraction
    score = (1 + CFG["low_income_bonus"]*(d["income_quintile"] <= 2)
             + CFG["rural_bonus"]*(d["region_type"] == REGIONS[2]))
    refunds = [np.full_like(w, budget/w.sum(), dtype=float), budget*score/np.sum(w*score)]
    net = 100*(cost - np.array(refunds))/d["income"]
    return cost, refunds, net


def cells(d):
    for region in REGIONS:
        for q in range(1, 6):
            yield region, q, (d["region_type"] == region) & (d["income_quintile"] == q)


def metrics(d, cost, net, mask):
    w = d["weight"][mask]
    a, b = net[:, mask]
    q = d["income_quintile"][mask]

    def avg(x):
        return np.average(x, weights=w)

    eps = 1e-10
    result = dict(weight_sum=w.sum(), mean_cost_eur=avg(cost[mask]),
                  benefit_to_loss=avg((a < -eps) & (b > eps)),
                  loss_to_benefit=avg((a > eps) & (b < -eps)))
    result["reversal_rate"] = result["benefit_to_loss"] + result["loss_to_benefit"]
    keep = (np.abs(a) > CFG["boundary_pp"]) & (np.abs(b) > CFG["boundary_pp"])
    result["retained_share"] = avg(keep)
    for key, flag in (("benefit_to_loss", (a < -eps) & (b > eps)),
                      ("loss_to_benefit", (a > eps) & (b < -eps))):
        result["filtered_"+key] = np.average(flag[keep], weights=w[keep]) if keep.any() else np.nan
    result["filtered_rate"] = result["filtered_benefit_to_loss"] + result["filtered_loss_to_benefit"]
    for name, x in zip("AB", (a, b)):
        result[name+"_mean_pct"] = avg(x)
        result[name+"_median_pct"] = quantiles(x, w, .5)
        result[name+"_loss_rate"] = avg(x > eps)
        if np.any(q == 5) and np.any(q == 1):
            result[name+"_gap_pp"] = (np.average(x[q == 5], weights=w[q == 5])
                                      - np.average(x[q == 1], weights=w[q == 1]))
    return result
