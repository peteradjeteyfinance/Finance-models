# Tesco PLC — DCF Valuation

A discounted cash flow valuation of Tesco PLC, built entirely from first principles in Python. Every function was hand-written and verified step-by-step against manually calculated expected values before being assembled into the full pipeline — this was a deliberate learning exercise, not a copy-pasted template, and the code reflects that (explicit, readable, no external valuation libraries).

## What this shows

- Free Cash Flow to the Firm (FCFF) forecasting from revenue growth, margin, tax, D&A, CapEx, and net working capital assumptions
- Cost of equity via CAPM, and Weighted Average Cost of Capital (WACC) from a two-source capital structure
- Present value discounting and Gordon Growth terminal value
- Enterprise Value → Equity Value → Fair Value per Share
- A two-way sensitivity table (fair value across a grid of WACC and terminal growth assumptions), to test how dependent the headline result is on any single assumption

## Data

Historical financials (FY2022–FY2025) are real, pulled from **WRDS Compustat Global** (Fundamentals Annual, GVKEY 100131). Market inputs (beta, risk-free rate, equity risk premium, cost of debt, market capitalisation) are from live market data as of September 2026. Nothing here is synthetic or illustrative — every number in the model traces back to a real filing or a real market quote.

## Results

| Metric | Value |
|---|---|
| Cost of equity (CAPM) | 7.98% |
| WACC | 6.64% |
| Enterprise Value | £65,682m |
| Equity Value | £55,645m |
| **Fair Value per Share** | **£8.79 (879p)** |
| Current market price | £4.65 (465p) |
| Model vs. market | +89.0% |

Terminal value makes up 80% of enterprise value — a reminder that a single-point DCF output is heavily dependent on long-run assumptions, which is exactly why the sensitivity table below matters more than the headline number on its own.

### Sensitivity: Fair Value/Share by WACC (rows) × Terminal Growth (columns)

| WACC \ g | 1.0% | 1.5% | 2.0% | 2.5% | 3.0% |
|---|---|---|---|---|---|
| 5.60% | 9.25 | 10.36 | 11.77 | 13.65 | 16.24 |
| 6.10% | 8.18 | 9.06 | 10.14 | 11.53 | 13.37 |
| 6.60% | 7.31 | 8.01 | 8.87 | 9.94 | 11.30 |
| 7.10% | 6.58 | 7.15 | 7.85 | 8.69 | 9.74 |
| 7.60% | 5.96 | 6.44 | 7.01 | 7.68 | 8.51 |

Even at the most conservative corner of this grid (WACC 7.6%, growth 1.0%), fair value (£5.96) still sits above the current market price (£4.65) — the model's conclusion that Tesco trades below intrinsic value holds up across a realistic range of assumptions, not just one favourable combination.

## A genuine finding worth noting

Tesco has **structurally negative net working capital** (approx. -6.7% of revenue): as a large grocery retailer, it collects cash from customers immediately while paying suppliers on longer terms, and turns inventory faster than it pays for it. This means *growth generates cash* rather than consuming it — the opposite of the typical textbook DCF assumption that growing a business ties up more working capital. It's a real, sector-specific dynamic the model correctly captures because it was built on Tesco's actual balance sheet data rather than generic assumptions.

## Methodology

**Free Cash Flow to the Firm:**
FCFF = EBIT × (1 − tax rate) + D&A − CapEx − ΔNWC

**Cost of equity (CAPM):**
Re = Risk-free rate + β × Equity Risk Premium

**WACC:**
WACC = (E/V) × Re + (D/V) × Rd × (1 − tax rate)

**Terminal value (Gordon Growth):**
TVₙ = FCFFₙ × (1 + g) / (WACC − g), discounted back to present value

**Valuation:**
Enterprise Value = PV(explicit FCFF) + PV(terminal value)
Equity Value = Enterprise Value − Net Debt
Fair Value / Share = Equity Value / Shares Outstanding

## Running it

```
python3 tesco_dcf.py
```

No external dependencies — pure Python standard library only.

## Files

- `tesco_dcf.py` — the full model: eight core functions, real Tesco inputs, and the sensitivity table, runnable end to end.
