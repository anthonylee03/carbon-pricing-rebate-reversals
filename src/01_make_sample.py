from common import CFG, REGIONS, SAMPLE, np, validate, write


def generate(seed, scale=1.0):
    rng = np.random.default_rng(seed)
    n = CFG["n"]
    r = rng.integers(0, 3, n)
    w = rng.uniform(.5, 1.5, n)
    y = rng.lognormal(np.log(36000), .55, n)
    order = np.argsort(y, kind="stable")
    q = np.empty(n, dtype=int)
    q[order] = 1 + np.floor(5 * (np.cumsum(w[order]) - .5*w[order]) / w.sum())
    low = (5-q)/4
    size = rng.integers(1, 6, n)
    car = np.clip(.2 + .23*r + rng.normal(0, .19*scale, n), 0, 1)
    heat = np.clip(.025 + .012*r + .04*low + rng.normal(0, .018*scale, n), .001, .25)
    travel = np.clip(.01 + .05*car + .03*low + rng.normal(0, .016*scale, n), .001, .25)
    tons = (.6 + .35*size + y*(heat + travel)*.001) * rng.lognormal(0, .32*scale, n)
    return dict(household_id=np.arange(1, n+1), region_type=np.array(REGIONS)[r],
                income=y, income_quintile=q, household_size=size, heating_fuel_share=heat,
                commute_fuel_share=travel, car_dependence=car, emission_intensity=tons, weight=w)


if __name__ == "__main__":
    data = generate(CFG["seed"])
    validate(data)
    write(SAMPLE, (dict(zip(data, row)) for row in zip(*data.values())))
