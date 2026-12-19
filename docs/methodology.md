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

For each price P in {50, 100, 150} EUR/tCO₂, let p denote pass-through, f the recycled fraction and z an emissions multiplier. Baseline p = f = z = 1. The assumed funding base is passed-through cost. This simplifying convention means changing p also changes funding.

- Annual cost in EUR is Cᵢ = P eᵢ p zᵢ. The common fund is F = f Σᵢ wᵢ Cᵢ.
- A uses aᵢ = 1. B uses aᵢ = 1 + 2 I(qᵢ ≤ 2) + 0.5 I(rᵢ = 2). A rural household in Q1 or Q2 receives 3.5 shares.
- Each design pays Rᵢ = F aᵢ / Σⱼ wⱼ aⱼ. Thus Σᵢ wᵢ Rᵢ = F. Any residual stays outside the household model.
- Net burden in EUR is Cᵢ − Rᵢ. The income share bᵢ = 100(Cᵢ − Rᵢ)/yᵢ is in percent. Negative denotes benefit and positive denotes loss. Absolute values up to 10⁻¹⁰ percentage points count as neutral for classification.

## Weighted indicators

For a group G define M(x) = Σᵢ∈G wᵢ xᵢ / Σᵢ∈G wᵢ. Report M(b) and the first sorted b reaching 50% of group weight. The same inverse weighted distribution gives the box and whisker percentiles. Averaging ratios differs from dividing aggregate net costs by aggregate income. Full recycling therefore allows a nonzero mean income share.

Loss rate = M(I(b > ε)). Benefit to loss = M(I(bᴬ < −ε and bᴮ > ε)). Loss to benefit = M(I(bᴬ > ε and bᴮ < −ε)). Their sum is the reversal rate. All denominators include neutral households. CSV rates are fractions from 0 to 1. The national progressivity gap is M_Q5(b) − M_Q1(b) in percentage points. A positive gap indicates a larger mean relative net burden at the top. This endpoint comparison ignores middle quintiles.

## Paired sensitivity analysis

Assumption for each of 500 draws with seed 202607: independently sample p and f from Uniform(0.70, 1.00) and σ from Uniform(0.05, 0.30). Draw independent household multipliers zᵢ = exp(Normal(−σ²/2, σ)), conditional mean one. Recompute the fund in every run. All three prices and both designs share each draw. The national summary uses linearly interpolated 5th, 50th and 95th percentiles across draws with equal draw weights. These are scenario ranges. They do not measure sampling error.

P and p multiply both cost and rebate, preserving signs for positive values apart from numerical ties. The fraction f and household shocks can change signs. Intervals need not center on the full-recycling baseline. No demand response, take-up friction, indirect prices, survey design, household equivalence adjustment or regional price variation is modeled.
