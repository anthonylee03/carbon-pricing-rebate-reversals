from common import CFG, TABLES, np, quantiles, sample, write
from model import DESIGNS, cells, emissions, fixed_budget, metrics, simulate

d = sample()
w = d["weight"]
fixed = fixed_budget(d)
groups, totals, changes = [], [], []
for price in CFG["prices"]:
    tons = emissions(d, price, CFG["pass_through"])
    revenue = price*np.sum(w*tons)
    for design in DESIGNS:
        key = dict(price=price, design=design)
        cost, refunds, net = simulate(d, price, budget=fixed if design=="fixed" else None)
        budget = np.sum(w*refunds[0])
        totals.append(dict(**key, mean_tco2=np.average(tons, weights=w), receipts_eur=revenue,
                           budget_eur=budget, balance_eur=revenue-budget,
                           **metrics(d, cost, net, slice(None))))
        for region, q, mask in cells(d):
            groups.append(dict(**key, region=region, quintile=q, n=int(mask.sum()),
                               **metrics(d, cost, net, mask)))
        a, b = net
        for direction, mask in (("benefit_to_loss", (a < -1e-10) & (b > 1e-10)),
                                ("loss_to_benefit", (a > 1e-10) & (b < -1e-10))):
            delta = (b-a)[mask]
            ps = [5, 25, 50, 75, 95]
            values = quantiles(delta, w[mask], np.array(ps)/100) if mask.any() else [np.nan]*5
            changes.append(dict(**key, direction=direction, n=len(delta), weight=w[mask].sum(),
                                **{f"p{p:02}_pp":v for p,v in zip(ps, values)}))
write(TABLES/"cells.csv", groups)
write(TABLES/"national.csv", totals)
write(TABLES/"changes.csv", changes)
