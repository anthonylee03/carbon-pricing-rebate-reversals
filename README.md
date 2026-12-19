Synthetic demo data for pipeline verification (not empirical policy estimates)

# Who Gains, Who Loses? Distributional Burden of Carbon Pricing and Rebate-Design Reversals (synthetic demo)

A weighted simulation tracks how 12,000 fictional households change status when an equal dividend becomes a targeted rebate.

## Research question

How do net burdens vary across regions and income quintiles, and what share of households switch between a net benefit and a net loss when the rebate changes?

## Pipeline

```text
01  Generate and validate households
          ↓
02  Compare equal and targeted rebates in 15 cells at three prices
          ↓
04  Repeat with 500 paired draws of uncertain inputs
          ↓
03  Render distributions, two reversal maps and interval comparisons
```

Run `python run_all.py` with the dependencies installed. The runner rebuilds the sample, CSV tables and 240 dpi PNG figures locally. Run `python -m pytest -q` afterwards to check the generated outputs. The [configuration](config/params.yaml) uses JSON-compatible YAML. [Data card](data/DATA_CARD.md) and [methods](docs/methodology.md) describe each assumption.

## Assumptions and measures

- Incomes are lognormal. The generator assigns higher expected fuel shares to rural and lower-income households, with random variation within groups.
- Baseline pass-through and recycling are both 100%. Prices are 50, 100 and 150 EUR/tCO₂. Household emissions are fixed across prices.
- A pays equal amounts per household. B adds two shares for Q1–Q2 and half a share for rural households to a base of one share. Both spend the same weighted budget.
- Net burden is cost less rebate, divided by annual income and multiplied by 100. Positive values count as losses. The Q5 minus Q1 mean gap measures relative progressivity in percentage points.
- Each direction of change uses the entire group's household weight as denominator. The sum gives the total reversal rate.

## Results

Synthetic demo data for pipeline verification (not empirical policy estimates)

At EUR 100/tCO₂ the simulated average gross cost is EUR 575.95. Under A the mean Q2 burden is −0.48% in metro areas and +0.03% in rural areas. Under B those means are −1.61% and −1.65%. The figure shows the variation behind those means.

![Weighted distributions by region and quintile](outputs/figures/fig1_burden.png)

In the baseline 23.12% of household weight moves from benefit to loss and 8.72% moves from loss to benefit. The total is 31.84% after rounding the unrounded sum. The maps locate these changes within each group.

![Two directions of change with a shared scale](outputs/figures/fig2_reversals.png)

Varying pass-through, recycling and emissions gives median rates of 18.07% and 12.14% respectively. Within each draw, prices scale costs and rebates together, so the reversal rates coincide.

![Median reversal rates and central 90 percent scenario intervals](outputs/figures/fig3_intervals.png)

[Cell estimates](outputs/tables/cells.csv) · [National estimates](outputs/tables/national.csv) · [Draws](outputs/tables/draws.csv) · [Intervals](outputs/tables/sensitivity.csv)

Each CSV begins with one comment line. Skip it before parsing headers. Fields ending in pct are percentages, pp are percentage points and rates are fractions.

## Limits and next steps

The exposure gradients and rebate rules are assumptions. The model omits behavior and indirect price effects. A future application would require documented household survey data, calibrated weights, locally validated conversion factors and consumption-based emission estimates.

## Reproduce

Open the project folder in a Python 3.12 environment with the required packages available locally.  
Install from a local wheel directory with `python -m pip install --no-index --find-links wheels -r requirements.txt` if needed.  
Run `python run_all.py` and open `outputs/figures`.
