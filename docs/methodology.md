Synthetic demo data for pipeline verification (not empirical policy estimates)

# Model and uncertainty

## Generation assumptions and dictionary

NumPy default_rng uses seed 202606 and 12,000 rows. Draws below are independent before the stated transformations. Normal parameters are mean and standard deviation. The generator draws vectors in the order below. Values are unrounded.

| Field | Definition and assumed process |
|---|---|
| household_id | Sequential identifier 1 through 12,000. |
| region_type | Uniform integer r = 0, 1 or 2 for 대도시 (metro), 중소도시 (smaller cities), 농어촌 (rural). |
| weight | Synthetic household mass w drawn uniformly from 0.5 to 1.5. No population calibration. |
| income | Annual EUR y = exp(Normal(ln(36000), 0.55)). |
| income_quintile | Sort by income, then ID. Let C be cumulative weight including the current row and W total weight. Assign q = 1 + floor(5(C − w/2)/W). Q1 is poorest. Define L = (5 − q)/4. |
| household_size | Uniform integer s from 1 to 5 people. |
| car_dependence | Unitless c = clip(0.20 + 0.23r + Normal(0, 0.19), 0, 1). |
| heating_fuel_share | Heating fuel spending divided by income, h = clip(0.025 + 0.012r + 0.04L + Normal(0, 0.018), 0.001, 0.25). |
| commute_fuel_share | Commuting fuel spending divided by income, t = clip(0.01 + 0.05c + 0.03L + Normal(0, 0.016), 0.001, 0.25). |
| emission_intensity | Annual household tonnes CO₂, e = (0.6 + 0.35s + 0.001y(h + t)) × exp(Normal(0, 0.32)). The assumed conversion is 0.001 tonnes per euro of fuel expenditure. |

Clipping bounds simulated shares. Noise leaves variation within cells. Rural and lower-income households have higher expected exposure shares by construction. These patterns cannot be used to infer real geographic or income differences. The per-household emission field is an annual total despite its name.

## Accounting assumptions

For carbon prices P of 50, 100 and 150 EUR/tCO₂, let p be consumer pass-through (baseline 1). Define D = 0.6 + 0.35s, H = 0.001yh and T = 0.001yt. With assumed fuel intensity 0.001 tCO₂/EUR the consumer price ratio is u = 1 + 0.001Pp. The household shock z is one at baseline.

- Demand assumption: heating elasticity α = −0.25 (range −0.40 to −0.10) and commuting elasticity β = −0.50 (range −0.80 to −0.20). These are illustrative inputs without empirical calibration.
- Adjusted tonnes Eᵢ = eᵢ zᵢ (D + H u^α + T u^β)/(D + H + T). The nonfuel component D is fixed. The original household variation in eᵢ is preserved. As u rises, the two fuel components shrink at different rates.
- Annual household cost Cᵢ = p P Eᵢ. Gross receipts G = P Σᵢ wᵢ Eᵢ. Suppliers absorb the unpassed amount outside this accounting. Net burden measures passed-through charges less transfers and omits changes in consumer surplus and other fuel spending.
- Full recycling uses F = G. The fixed envelope uses F = baseline G at EUR 100/tCO₂ for the original sample, held constant across prices, draws and noise scales. A negative G − F requires outside funding. At EUR 50 the illustrative shortfall is about EUR 3.32 million across synthetic weights. At EUR 100/tCO₂ both rules give identical baseline results by construction because they distribute the same gross receipts using the same allocation formulas. Simulated receipts can differ from the fixed amount in individual draws. Both allocation rules use the same F within each scenario.
- A uses aᵢ = 1. B uses aᵢ = 1 + 2 I(qᵢ ≤ 2) + 0.5 I(rᵢ = 2). A rural household in Q1 or Q2 receives 3.5 shares.
- Each design pays Rᵢ = F aᵢ / Σⱼ wⱼ aⱼ. Thus Σᵢ wᵢ Rᵢ = F.
- Net burden in EUR is Cᵢ − Rᵢ. The income share bᵢ = 100(Cᵢ − Rᵢ)/yᵢ is in percent. Negative denotes benefit and positive denotes loss. Absolute values up to 10⁻¹⁰ percentage points count as neutral for classification.

## Weighted indicators

For a group G define M(x) = Σᵢ∈G wᵢ xᵢ / Σᵢ∈G wᵢ. Report M(b) and the first sorted b reaching 50% of group weight. The same inverse weighted distribution gives the box and whisker percentiles. Averaging ratios differs from dividing aggregate net costs by aggregate income. Full recycling therefore allows a nonzero mean income share.

Loss rate = M(I(b > ε)). Benefit to loss = M(I(bᴬ < −ε and bᴮ > ε)). Loss to benefit = M(I(bᴬ > ε and bᴮ < −ε)). Their sum is the reversal rate. All denominators include neutral households. CSV rates are fractions from 0 to 1. The national progressivity gap is M_Q5(b) − M_Q1(b) in percentage points. A positive gap indicates a larger mean relative net burden at the top. This endpoint comparison ignores middle quintiles.

## Size of a switch and boundary check

For each direction separately, changes.csv gives the weighted 5th, 25th, 50th, 75th and 95th percentiles of Δ = bᴮ − bᴬ in percentage points among switchers. The n column is an unweighted count. In cells.csv and national.csv, filtered rates exclude the union of |bᴬ| ≤ 0.1 and |bᴮ| ≤ 0.1 from numerator and denominator. Retained share reports remaining weight relative to all weight. An empty group has undefined filtered rates. This selection can itself change with price as burdens move away from zero.

## Paired sensitivity and the gap from the baseline

Assumption for each of 500 draws with seed 202607: draw p uniformly from 0.70 to 1.00, σ uniformly from 0.05 to 0.30 and each elasticity independently and uniformly over its stated range. Set independent household zᵢ = exp(Normal(−σ²/2, σ)), conditional mean one. Prices, budgets and allocation rules share shocks within each draw. Use linearly interpolated percentiles 5, 50 and 95 of each national metric, weighting draws equally. Total reversal rates are summed within draws before taking quantiles. These scenario intervals do not measure sampling uncertainty.

At EUR 100, decomposition.csv adds one source of variation at a time. The following weighted total reversal percentages are pipeline outputs under those assumptions.

**환급 재원 규칙 (Rebate funding rule)**

| Inputs varied cumulatively | Full recycling | Fixed budget |
|---|---:|---:|
| Point inputs | 31.94 | 31.94 |
| Elasticities | 31.93 | 31.96 |
| Also pass-through | 31.49 | 31.51 |
| Also emissions shocks | 29.91 | 29.99 |

A household switches when its cost lies strictly between its two rebates. Random elasticities alone barely change this ordering. Baseline pass-through is the upper endpoint of its range. Lower pass-through shifts costs relative to gross-receipt funding. Dispersion in emissions then moves some households into the switching interval and others out. In this sample the latter effect dominates, with the largest median drop at this step (1.58 and 1.52 percentage points). Mean-one shocks need not preserve threshold probabilities. This ordered comparison depends on interactions and the order chosen. It is not a causal attribution.

The previous random refund fraction conflicts with full recycling and a strictly fixed envelope. We preserve it only as a separate stress_partial diagnostic multiplying each envelope by a common independent Uniform(0.70, 1.00) draw. It is excluded from Fig. 3 and the main intervals.

### Where the baseline falls in Figure 3

The orange diamond is a deterministic scenario. The blue interval covers the middle 90% of simulated rates. Its endpoints need not enclose the diamond. Using unrounded outputs, the baseline exceeds the 95th percentile by 0.078, 0.083 and 0.089 percentage points under full recycling at EUR 50, 100 and 150 respectively. Under the fixed budget it exceeds that percentile by 1.142 points at EUR 50 and 0.086 at EUR 100. At EUR 150 the fixed baseline (28.16%) lies inside the interval (27.41%–31.45%).

**Input positions.** Both elasticity ranges are symmetric around their baseline values. Pass-through is uniform and symmetric about 0.85, but its baseline of 1 is the upper endpoint. Every simulated change from that baseline is downward. Baseline additional volatility is zero, outside the simulated σ range of 0.05–0.30. Thus even symmetric parameter distributions need not center the experiment on the baseline.

**Paired checks.** We replayed the 500 draws in `src/04_sensitivity.py` with seed 202607, changing one input at a time in `simulate`. The table shows the 95th percentile of total reversal rates. The fixed envelope always uses the original EUR 100 baseline.

| Diagnostic | Fixed EUR 50 | Full EUR 100 | Fixed EUR 100 |
|---|---:|---:|---:|
| Original draws | 17.33% | 31.85% | 31.85% |
| Hold pass-through at 1 | 18.44% | 32.05% | 32.05% |
| Remove additional emissions shocks (z = 1) | 17.80% | 32.24% | 32.26% |
| Vary only elasticities | 18.66% | 32.00% | 32.03% |
| Substitute symmetric shocks of equal conditional variance | 17.38% | 31.77% | 31.79% |

At EUR 50 the fixed budget already exceeds receipts. Lower pass-through reduces household charges while leaving both transfers unchanged. More charges fall below both rebates, narrowing the group that switches in this sample. Holding pass-through at 1 closes nearly all of the upper-end gap. At EUR 100, holding either pass-through or additional noise at baseline brings the baseline inside the interval. At EUR 150 under fixed funding, lower charges can move households into the switching interval instead.

**Shock shape.** The lognormal multiplier has mean one, a median below one and a right tail. To check whether this asymmetry is necessary, we substituted a uniform multiplier on [1 − a, 1 + a] with a = √(3(exp(σ²) − 1)), using NumPy default_rng seeded with 55 plus the zero-based draw index. The gap persists with symmetric shocks. Dispersion and the nonlinear test of whether charges fall between rebates matter even without skew. This diagnostic also changes tail shape, so it cannot isolate a pure skewness effect. These checks leave the published simulation unchanged.

## Heterogeneity and limits

Reversal rates depend strongly on assumed heterogeneity. With the same seed, multiply the standard deviations for car dependence, both fuel shares and baseline log emissions by 0.5, 1 or 1.5 before clipping or exponentiation. Household incomes, weights, sizes and regions stay unchanged.

The entries below are assumed standard deviations of the generator shocks, before clipping or exponentiation. The last column applies to the baseline log multiplier, separate from Monte Carlo σ.

| Level | Scale | Car dependence | Heating share | Commuting share | Log emissions |
|---|---:|---:|---:|---:|---:|
| Low | 0.5× | 0.095 | 0.009 | 0.008 | 0.16 |
| Baseline | 1.0× | 0.190 | 0.018 | 0.016 | 0.32 |
| High | 1.5× | 0.285 | 0.027 | 0.024 | 0.48 |

At EUR 100 under full recycling, reversal rates are 33.49%, 31.94% and 27.25%. The lognormal multiplier has fixed log location, so changing dispersion can also shift mean emissions. This joint stress test does not identify separate causal effects.

Full recycling largely offsets higher prices through larger transfers. Only changes in relative emissions shift baseline sign crossings there. A fixed envelope instead changes the ratio of transfers to costs directly. Elasticities are constant across households within each fuel. No indirect price effects, regional fuel prices, behavioral adaptation over time, survey inference or financing incidence are modeled.
