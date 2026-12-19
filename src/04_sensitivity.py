import runpy
from common import CFG, ROOT, TABLES, np, sample, write
from model import DESIGNS, EL, fixed_budget, metrics, simulate

d = sample()
fixed = fixed_budget(d)
rng = np.random.default_rng(CFG["seed"]+1)
draws, decomposition, levels = [], [], []
generate = runpy.run_path(str(ROOT/"src/01_make_sample.py"))["generate"]
for scale in CFG["noise_scales"]:
    alt = generate(CFG["seed"], scale)
    for design in DESIGNS:
        for price in CFG["prices"]:
            cost, _, net = simulate(alt, price, budget=fixed if design=="fixed" else None)
            levels.append(dict(scale=scale, price=price, design=design,
                               **metrics(alt, cost, net, slice(None))))
write(TABLES/"heterogeneity.csv", levels)

for i in range(CFG["draws"]):
    p = rng.uniform(*CFG["pass_range"])
    sigma = rng.uniform(*CFG["sigma_range"])
    h, t = [rng.uniform(*EL[key+"_range"]) for key in ("heating", "commute")]
    noise = rng.lognormal(-sigma**2/2, sigma, len(d["weight"]))
    fraction = rng.uniform(*CFG["stress_refund_range"])
    for design in DESIGNS:
        kwargs = dict(budget=fixed if design=="fixed" else None, heating=h, commute=t)
        for price in CFG["prices"]:
            cost, _, net = simulate(d, price, p, noise=noise, **kwargs)
            m = metrics(d, cost, net, slice(None))
            draws.append(dict(draw=i+1, price=price, design=design, pass_through=p,
                              heating=h, commute=t, sigma=sigma, **m))
            if price == CFG["fixed_reference_price"]:
                row = dict(design=design, draw=i+1, price=price, joint=m["reversal_rate"])
                for label, args in (("point", dict(budget=kwargs["budget"])),
                                    ("elasticities", kwargs),
                                    ("plus_pass", dict(**kwargs, pass_through=p)),
                                    ("stress_partial", dict(**kwargs, pass_through=p,
                                                            noise=noise, stress_fraction=fraction))):
                    _, _, (a, b) = simulate(d, price, **args)
                    flip = ((a < -1e-10) & (b > 1e-10)) | ((a > 1e-10) & (b < -1e-10))
                    row[label] = np.average(flip, weights=d["weight"])
                decomposition.append(row)
write(TABLES/"draws.csv", draws)
summary, effects = [], []
for design in DESIGNS:
    for stage in ("point","elasticities","plus_pass","joint","stress_partial"):
        values = [r[stage] for r in decomposition if r["design"] == design]
        effects.append(dict(design=design, price=CFG["fixed_reference_price"], stage=stage,
                            median_reversal=np.median(values)))
    for price in CFG["prices"]:
        subset = [r for r in draws if r["price"] == price and r["design"] == design]
        for key in m:
            if key == "weight_sum":
                continue
            lo, med, hi = np.quantile([r[key] for r in subset], [.05, .5, .95])
            summary.append(dict(price=price, design=design, metric=key, p05=lo, median=med, p95=hi))
write(TABLES/"sensitivity.csv", summary)
write(TABLES/"decomposition.csv", effects)
