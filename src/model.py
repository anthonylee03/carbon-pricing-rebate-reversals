from common import CFG, REGIONS, np, quantiles


def simulate(d, price, pass_through=CFG["pass_through"], fraction=CFG["refund_fraction"], noise=1):
    w = d["weight"]
    cost = price * d["emission_intensity"] * noise * pass_through
    budget = fraction * np.sum(cost*w)
    score = (1 + CFG["low_income_bonus"]*(d["income_quintile"] <= 2)
             + CFG["rural_bonus"]*(d["region_type"] == REGIONS[2]))
    refunds = [np.full_like(w, budget/w.sum()), budget*score/np.sum(w*score)]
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
    for name, x in zip("AB", (a, b)):
        result[name+"_mean_pct"] = avg(x)
        result[name+"_median_pct"] = quantiles(x, w, .5)
        result[name+"_loss_rate"] = avg(x > eps)
        if np.any(q == 5) and np.any(q == 1):
            result[name+"_gap_pp"] = (np.average(x[q == 5], weights=w[q == 5])
                                      - np.average(x[q == 1], weights=w[q == 1]))
    return result
