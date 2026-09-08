"""
Tesco PLC - DCF Valuation
Built from real Compustat Global (WRDS) data, FY2022-FY2025, plus current
market data (Sept 2026). All functions below were written and verified
step-by-step from first principles (see the accompanying write-up).
"""


def calculate_fcff(ebit, tax_rate, da, capex, delta_nwc):
    fcff = ebit * (1 - tax_rate) + da - capex - delta_nwc
    return fcff


def forecast_revenue(revenue_0, growth_rates):
    forecast_rev = []
    current = revenue_0
    for g in growth_rates:
        current = current * (1 + g)
        forecast_rev.append(current)
    return forecast_rev


def build_fcff_forecast(revenues, revenue_0, ebit_margin, tax_rate, da_pct, capex_pct, nwc_pct):
    fcff_list = []
    nwc_prev = revenue_0 * nwc_pct
    for r in revenues:
        ebit = r * ebit_margin
        da = r * da_pct
        capex = r * capex_pct
        nwc_now = r * nwc_pct
        delta_nwc = nwc_now - nwc_prev
        fcff = calculate_fcff(ebit, tax_rate, da, capex, delta_nwc)
        fcff_list.append(fcff)
        nwc_prev = nwc_now
    return fcff_list


def discount_cash_flows(fcff_list, discount_rate):
    pv_list = []
    year = 1
    for cf in fcff_list:
        pv = cf / (1 + discount_rate) ** year
        pv_list.append(pv)
        year = year + 1
    return pv_list


def cost_of_equity(risk_free_rate, beta, equity_risk_premium):
    cost_of_equity_capm = risk_free_rate + (beta * equity_risk_premium)
    return cost_of_equity_capm


def wacc(cost_of_equity, cost_of_debt_pretax, market_value_equity, market_value_debt, tax_rate):
    total_value = market_value_equity + market_value_debt
    equity_weight = market_value_equity / total_value
    debt_weight = market_value_debt / total_value
    wacc_value = (equity_weight * cost_of_equity) + (debt_weight * cost_of_debt_pretax * (1 - tax_rate))
    return wacc_value


def terminal_value(last_fcff, wacc_rate, growth_rate, num_years):
    tv_undiscounted = last_fcff * (1 + growth_rate) / (wacc_rate - growth_rate)
    pv_tv = tv_undiscounted / (1 + wacc_rate) ** num_years
    return pv_tv


def dcf_valuation(pv_fcff_list, pv_terminal_value, net_debt, shares_outstanding):
    pv_explicit = sum(pv_fcff_list)
    enterprise_value = pv_explicit + pv_terminal_value
    equity_value = enterprise_value - net_debt
    fair_value_per_share = equity_value / shares_outstanding
    return fair_value_per_share


def sensitivity_table(wacc_values, growth_values, revenue_0, revenue_growth, ebit_margin, tax_rate, da_pct, capex_pct, nwc_pct, net_debt, shares_outstanding):
    revenues  = forecast_revenue(revenue_0, revenue_growth)
    fcff_list = build_fcff_forecast(revenues, revenue_0, ebit_margin, tax_rate, da_pct, capex_pct, nwc_pct)
    results = []
    for w in wacc_values:
        for g in growth_values:
            pv_fcff_list = discount_cash_flows(fcff_list, w)
            pv_tv = terminal_value(fcff_list[-1], w, g, len(fcff_list))
            fair_value = dcf_valuation(pv_fcff_list, pv_tv, net_debt, shares_outstanding)
            results.append({"wacc": w, "growth": g, "fair_value": fair_value})
    return results




REVENUE_0 = 69916              # FY2025 net sales, GBP m
REVENUE_GROWTH = [0.025, 0.022, 0.020, 0.020, 0.018]   # tapering, based on decelerating historical trend
EBIT_MARGIN = 0.043             # 4-year average, stable at ~4.2-4.8%
TAX_RATE = 0.25                 # matches UK statutory rate + 4yr effective average
DA_PCT_REVENUE = 0.026
CAPEX_PCT_REVENUE = 0.017
NWC_PCT_REVENUE = -0.067        # NEGATIVE - Tesco has structurally negative working capital

RISK_FREE_RATE = 0.0507         # UK 10-year gilt yield
BETA = 0.58                     # 5-year beta, low (defensive consumer staples)
EQUITY_RISK_PREMIUM = 0.0501    # Damodaran UK ERP estimate

COST_OF_DEBT_PRETAX = 0.052     # Tesco's own interest expense / total debt, FY2025
MARKET_VALUE_EQUITY = 29930     # GBP m, current market cap
MARKET_VALUE_DEBT = 14666       # GBP m, book value of debt (dltt + dlc), FY2025 - standard proxy for market value of debt

NET_DEBT = 10037                # GBP m: (dltt + dlc) - che, FY2025
SHARES_OUTSTANDING = 6330       # millions, current (post-buybacks)
TERMINAL_GROWTH = 0.02



if __name__ == "__main__":
    revenues = forecast_revenue(REVENUE_0, REVENUE_GROWTH)
    fcff_list = build_fcff_forecast(
        revenues, REVENUE_0, EBIT_MARGIN, TAX_RATE, DA_PCT_REVENUE, CAPEX_PCT_REVENUE, NWC_PCT_REVENUE
    )

    ke = cost_of_equity(RISK_FREE_RATE, BETA, EQUITY_RISK_PREMIUM)
    w = wacc(ke, COST_OF_DEBT_PRETAX, MARKET_VALUE_EQUITY, MARKET_VALUE_DEBT, TAX_RATE)

    pv_fcff_list = discount_cash_flows(fcff_list, w)
    pv_tv = terminal_value(fcff_list[-1], w, TERMINAL_GROWTH, len(fcff_list))

    fair_value = dcf_valuation(pv_fcff_list, pv_tv, NET_DEBT, SHARES_OUTSTANDING)

    print("=" * 60)
    print("TESCO PLC - DCF VALUATION (real WRDS + market data)")
    print("=" * 60)
    print(f"Cost of equity (CAPM):        {ke:.2%}")
    print(f"WACC:                         {w:.2%}")
    print()
    print("5-Year Revenue Forecast (GBPm):", [round(r, 0) for r in revenues])
    print("5-Year FCFF Forecast (GBPm):   ", [round(f, 0) for f in fcff_list])
    print("5-Year PV of FCFF (GBPm):      ", [round(p, 0) for p in pv_fcff_list])
    print()
    pv_explicit = sum(pv_fcff_list)
    enterprise_value = pv_explicit + pv_tv
    equity_value = enterprise_value - NET_DEBT
    print(f"PV of explicit FCFF:          GBP{pv_explicit:,.0f}m")
    print(f"PV of terminal value:         GBP{pv_tv:,.0f}m  ({pv_tv/enterprise_value:.0%} of EV)")
    print(f"Enterprise Value:             GBP{enterprise_value:,.0f}m")
    print(f"Less: Net Debt:               GBP{NET_DEBT:,.0f}m")
    print(f"Equity Value:                 GBP{equity_value:,.0f}m")
    print(f"Shares Outstanding:           {SHARES_OUTSTANDING:,.0f}m")
    print(f"Fair Value per Share:         GBP{fair_value:.2f}  ({fair_value*100:.0f}p)")
    print()
    current_price = 4.65
    premium = (fair_value / current_price - 1)
    print(f"Current market price:         GBP{current_price:.2f} (465p)")
    print(f"Model vs. market:             {premium:+.1%}")

    print()
    print("=" * 60)
    print("SENSITIVITY: FAIR VALUE/SHARE BY WACC x TERMINAL GROWTH")
    print("=" * 60)

    wacc_values = [0.056, 0.061, 0.066, 0.071, 0.076]
    growth_values = [0.010, 0.015, 0.020, 0.025, 0.030]

    sens_results = sensitivity_table(
        wacc_values, growth_values, REVENUE_0, REVENUE_GROWTH, EBIT_MARGIN, TAX_RATE,
        DA_PCT_REVENUE, CAPEX_PCT_REVENUE, NWC_PCT_REVENUE, NET_DEBT, SHARES_OUTSTANDING
    )

    header = "WACC \\ g".ljust(10) + "".join(f"{g:>10.1%}" for g in growth_values)
    print(header)
    for wv in wacc_values:
        row = f"{wv:>9.2%} "
        for gv in growth_values:
            match = [r["fair_value"] for r in sens_results if r["wacc"] == wv and r["growth"] == gv][0]
            row += f"{match:>10.2f}"
        print(row)