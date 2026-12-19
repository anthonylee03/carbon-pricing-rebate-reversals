Synthetic demo data for pipeline verification (not empirical policy estimates)

How does the way carbon revenue is returned to households change who gains and who loses at the same carbon price? Could switching from a flat dividend to a targeted rebate reverse the outcome for households in different regions and income groups?

# Who Gains, Who Loses? Distributional Burden of Carbon Pricing and Rebate-Design Reversals (synthetic demo)

A weighted simulation tracks how 12,000 fictional households change status when an equal dividend becomes a targeted rebate.

## Research question

How do net burdens vary across regions and income quintiles, and what share of households switch between a net benefit and a net loss when the rebate changes?

## Pipeline

```text
01  Generate and validate households
          ↓
02  Compare equal and targeted rebates in 15 cells under two funding rules at three prices
          ↓
04  Repeat with 500 paired draws of uncertain inputs
          ↓
03  Render distributions, two reversal maps and interval comparisons
```

Run `python run_all.py` with the dependencies installed. The runner rebuilds the sample, CSV tables and 240 dpi PNG figures locally. Run `python -m pytest -q` afterwards to check the generated outputs. The [configuration](config/params.yaml) uses JSON-compatible YAML. [Data card](data/DATA_CARD.md) and [methods](docs/methodology.md) describe each assumption.

## Assumptions and measures

- Incomes are lognormal. The generator assigns higher expected fuel shares to rural and lower-income households, with random variation within groups.
- Baseline pass-through is 100%. Prices are 50, 100 and 150 EUR/tCO₂. Assumed heating and commuting elasticities are −0.25 and −0.50. Full recycling tracks gross receipts. The fixed budget equals baseline gross receipts at EUR 100/tCO₂, so the two funding rules give identical baseline results at that price by construction.
- A pays equal amounts per household. B adds two shares for Q1–Q2 and half a share for rural households to a base of one share. Both spend the same weighted budget.
- Net burden is cost less rebate, divided by annual income and multiplied by 100. Positive values count as losses. The Q5 minus Q1 mean gap measures relative progressivity in percentage points.
- Each direction of change uses the entire group's household weight as denominator. The sum gives the total reversal rate.

## Results

Synthetic demo data for pipeline verification (not empirical policy estimates)

Under these synthetic assumptions, the share switching between benefit and loss at EUR 100/tCO₂ has a Monte Carlo median of **29.91%** (5th–95th percentiles **26.81%–31.85%**) with full recycling and **29.99%** (**26.99%–31.85%**) with a fixed budget. The intervals summarize 500 paired scenarios and do not measure sampling error.

At the EUR 100/tCO₂ baseline, households that switched from benefit to loss saw a relatively small median change in net burden of +0.56 percentage points of income. The median change in the other direction was −1.49 percentage points. Under at least one rebate design, 19.20% of weighted households were within ±0.1 percentage points of zero. These households accounted for 32.5% of weighted reversals, so a substantial share of switches involved a small gain or loss near zero. Excluding these households from both the numerator and denominator lowered the [baseline reversal rate](outputs/tables/national.csv) from 31.94% to **26.66%** under both funding rules (`filtered_rate` = `0.26662404421681457`).

Under full revenue recycling, reversal rates differ little across price levels; by construction, the sign pattern depends only weakly on the price scale.
The size of the reversal rates depends strongly on the assumed heterogeneity of the synthetic data. They are not empirical policy estimates.

| EUR/tCO₂ | 환급 재원 규칙 (Rebate funding rule) | Monte Carlo median | 5th–95th percentiles | Baseline (reference) |
|---:|---|---:|---:|---:|
| 50 | Full recycling | **29.88%** | 26.75%–31.77% | 31.85% |
| 50 | Fixed budget | **12.80%** | 8.29%–17.33% | 18.47% |
| 100 | Full recycling | **29.91%** | 26.81%–31.85% | 31.94% |
| 100 | Fixed budget | **29.99%** | 26.99%–31.85% | 31.94% |
| 150 | Full recycling | **29.95%** | 26.85%–31.91% | 32.00% |
| 150 | Fixed budget | **29.63%** | 27.41%–31.45% | 28.16% |

At EUR 100 the baseline rates match by design. Only full recycling follows simulated receipts. At EUR 50 the fixed budget exceeds baseline receipts and requires external financing. The [methods](docs/methodology.md#where-the-baseline-falls-in-figure-3) explain why a baseline can exceed the simulated 95th percentile.

![Monte Carlo intervals and baseline reversal rates by rebate funding rule](outputs/figures/fig3_intervals.png)

**Baseline details.** Figures 1 and 2 use full recycling at EUR 100/tCO₂.

![Weighted distributions by region and quintile](outputs/figures/fig1_burden.png)

![Two directions of change with a shared scale](outputs/figures/fig2_reversals.png)

[Switch sizes](outputs/tables/changes.csv) · [Noise scenarios](outputs/tables/heterogeneity.csv) · [Cell estimates](outputs/tables/cells.csv) · [National estimates](outputs/tables/national.csv) · [Draws](outputs/tables/draws.csv) · [Intervals](outputs/tables/sensitivity.csv)

Each CSV begins with one comment line. Skip it before parsing headers. Fields ending in pct are percentages, pp are percentage points and rates are fractions.

## Limits and next steps

The exposure gradients and rebate rules are assumptions. Reversal rates depend strongly on assumed heterogeneity. For EUR 100 with full recycling the low, middle and high noise scenarios yield 33.49%, 31.94% and 27.25%. Demand responses are assumed, and the model omits indirect price effects and financing incidence.

1. Link documented household survey microdata to the model inputs.
2. Calibrate household weights and apply locally validated emission conversion factors.
3. Estimate consumption-based emissions across household purchases.

## Reproduce

Open a terminal in the project folder with Python 3.12 installed.

1. Create a virtual environment with `python -m venv .venv`.
2. Activate it using the command for your system.
   - macOS or Linux (Bash or Zsh) — `source .venv/bin/activate`
   - Windows PowerShell — `.\.venv\Scripts\Activate.ps1`
   - Windows Command Prompt — `.venv\Scripts\activate.bat`
3. Install the dependencies with `python -m pip install -r requirements.txt`.
4. Run the pipeline with `python run_all.py`.
5. Open `outputs/figures/` and check that all three PNG charts are present.
6. Run the tests with `python -m pytest -q`.
