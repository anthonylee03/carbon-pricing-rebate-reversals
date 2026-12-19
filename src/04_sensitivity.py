from common import CFG, TABLES, np, sample, write
from model import metrics, simulate

d = sample()
rng = np.random.default_rng(CFG["seed"]+1)
draws = []
for i in range(CFG["draws"]):
    p, f, sigma = [rng.uniform(*CFG[key]) for key in ("pass_range","refund_range","sigma_range")]
    noise = rng.lognormal(-sigma**2/2, sigma, len(d["weight"]))
    # Paired prices share the same household shocks within a draw.
    for price in CFG["prices"]:
        cost, _, net = simulate(d, price, p, f, noise)
        draws.append(dict(draw=i+1, price=price, pass_through=p, refund_fraction=f,
                          sigma=sigma, **metrics(d, cost, net, slice(None))))
write(TABLES/"draws.csv", draws)
summary = []
for price in CFG["prices"]:
    subset = [r for r in draws if r["price"] == price]
    for key in list(draws[0])[6:]:
        lo, med, hi = np.quantile([r[key] for r in subset], [.05, .5, .95])
        summary.append(dict(price=price, metric=key, p05=lo, median=med, p95=hi))
write(TABLES/"sensitivity.csv", summary)
