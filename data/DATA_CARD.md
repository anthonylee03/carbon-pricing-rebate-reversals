Synthetic demo data for pipeline verification (not empirical policy estimates)

# Household data card

The file `synthetic/household_burden_demo.csv` is entirely computer-generated. No household records, survey weights or measured emissions were used. One row represents a fictional household in a single year. All numeric choices below are assumptions. The file is UTF-8 with a leading comment line. Skip that line when reading CSV.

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
