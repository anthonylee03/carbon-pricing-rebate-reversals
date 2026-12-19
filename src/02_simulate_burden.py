from common import CFG, TABLES, sample, write
from model import cells, metrics, simulate

d = sample()
groups, totals = [], []
for price in CFG["prices"]:
    cost, refunds, net = simulate(d, price)
    totals.append(dict(price=price, **metrics(d, cost, net, slice(None))))
    for region, q, mask in cells(d):
        groups.append(dict(price=price, region=region, quintile=q, n=int(mask.sum()),
                           **metrics(d, cost, net, mask)))
write(TABLES/"cells.csv", groups)
write(TABLES/"national.csv", totals)
