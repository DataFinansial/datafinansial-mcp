# Financial semantics

Use live response schemas and metadata as the authority for available fields. The following conventions are essential to interpreting DataFinansial research results.

## Periods and coverage

- Annual flow values cover a full fiscal year; balance-sheet amounts are point-in-time stocks. Read the point's actual period boundaries and `period_semantics`.
- Interim flow figures are generally year-to-date. Q2/H1 can mean six months and Q3/9M nine months; do not relabel them as standalone quarters. Deriving a discrete quarter requires compatible cumulative inputs and an explicitly stated subtraction method.
- Use an explicit common period for cross-company comparisons. `latest_fy` selects each issuer's latest available year and may mix years. A report's collection or ingestion time does not prove its issuer release date or make it the latest fiscal report.
- Current served historical values can incorporate restatements. Do not claim historical point-in-time availability or construct a backtest from them without a separate availability source.
- Published facts, extracted facts, report inventory and company-directory coverage are different. A report can exist without published financial facts. A missing year, `empty_reason`, null value or withheld value is unavailable evidence; it is never zero.

## Values, currencies and dimensions

Returned canonical values and statement-row values are already scaled to full reported-currency units. A statement printing `1,000` in millions represents one billion units, but do not multiply a returned full-unit value by its printed scale again. Preserve exact decimal strings for calculations; abbreviate only in the final display and identify the display scale. Indonesian billions are “miliar” (10^9) and trillions are “triliun” (10^12). Screening thresholds accept numbers or signed decimal/scientific strings of at most 128 ASCII characters. Preserve accepted threshold strings exactly rather than rounding them for the query.

Match number separators to the answer language: Indonesian `Rp1.250,5 miliar` and English `IDR 1,250.5 billion` express the same amount. Label scaled table columns with their display unit, such as `Nilai (Rp miliar)`; reserve `Nilai penuh` or `full units` for unscaled amounts. In mixed-language answers, state the separator convention or use ungrouped numbers with explicit units.

Absolute IDR and USD amounts cannot be summed or ranked together. Currency filters select reporters; they do not convert amounts. Only perform FX conversion when the user needs it and a separate sourced rate, date and method are available. Compare consolidated versus parent-only amounts explicitly; prefer the same accounting basis across operands and issuers.

## Metrics

Canonical concepts: `revenue`, `cost_of_revenue`, `gross_profit`, `finance_costs`, `profit_before_tax`, `income_tax`, `net_income`, `net_income_parent`, `total_assets`, `current_assets`, `total_liabilities`, `current_liabilities`, `total_equity`, `equity_parent`, `cash_and_equivalents`, `inventories`, `operating_cash_flow`, `investing_cash_flow`, `financing_cash_flow`, `capital_expenditure`, `dividends`.

Derived metrics: `gross_margin`, `net_margin`, `operating_cash_flow_margin`, `roe`, `roa`, `liabilities_to_equity`, `liabilities_to_assets`, `asset_turnover`, `revenue_growth`, `net_income_growth`, `operating_cash_flow_growth`. English and Indonesian aliases can be accepted by the server; use canonical names for reproducible requests. Source statement rows beyond these concepts remain accessible through `get_report_line_items` where extraction exists.

| Metric | Interpretation |
| --- | --- |
| Margins | Gross profit, net income or operating cash flow divided by same-period revenue; `0.15` means 15%. |
| ROE / ROA | Net income divided by an average of the current and prior comparable stock balance. Annual values use the prior FY endpoint. Interim results use YTD profit and same-period prior-year stock averages, without annualization; state this convention. |
| Asset turnover | Revenue divided by average assets; show as times (×), with the period and averaging convention. |
| Liabilities-to-equity/assets | Total liabilities divided by equity/assets; these are not interest-bearing borrowing ratios. A DER alias does not change the numerator. |
| Growth | Current / prior comparable value − 1. Zero denominators, missing prior periods and incompatible periods do not establish a valid growth figure. Negative prior values require a plain-language caveat. |
| Bank revenue | The published `revenue` fact. Do not add interest income and other operating income into a revenue total. There is no bank revenue sum concept. Banks still have no gross profit or inventories. |
| Dividends | Cash dividends paid, rather than per-share dividends, payout yield or an announcement. |
| Parent versus total | `net_income` and `total_equity` include non-controlling interests; `net_income_parent` and `equity_parent` are the owners-of-the-parent amounts. Each is published only from its own reported row; do not substitute one for the other. |
| Signs | `cost_of_revenue`, `finance_costs`, `capital_expenditure` and `dividends` are unsigned amounts even when the statement prints them in parentheses. `income_tax`, `investing_cash_flow` and `financing_cash_flow` keep the reported sign: a negative value is a tax expense or a net outflow. |
| Banks | Banks have no `cost_of_revenue`, `gross_profit`, `inventories`, `current_assets` or `current_liabilities`, and their interest expense is not published as `finance_costs`. |

Every reported amount equals the company's own IDX XBRL filing figure for the same period within rounding tolerance. An amount without such a match is not returned; treat it as missing.

For every calculated value, keep `calculated: true`, the formula, `calculation_version`/`definition_version`, and the input fact ids (`fact_ids`, `provenance_refs`, or `source_fact_version_ids`, depending on the tool). A `metric:...` ID is not a canonical fact ID. A calculated value is not a reported figure. Joint currency, basis and period compatibility is required even if an individual operand has good evidence. Preserve a sanity `withheld_reason` and quality warnings. A withheld calculated amount is null. Independently verified numbers still cannot be combined under an invalid formula.

Prefer a served calculated metric when it supports the requested calculation. Format it once according to its metric and returned `calculation.value_unit`: margins, ROE/ROA and growth can use percentages (`0.15` becomes 15%), while asset turnover and liabilities ratios remain multiples (`0.15` becomes 0.15×). Do not reconstruct it from rounded or abbreviated display amounts. For additional client calculations, use an available deterministic calculator or decimal code with the exact checked input strings and compatibility checks, then round the final display. A display table is not a new set of calculation inputs.

For a bank margin or comparison, use the published revenue fact as the denominator. Do not sum interest income and other operating income and call that sum revenue. A statement may show separate sharia income, fees, trading income or other rows. Name those printed labels when they matter to the user's definition, and do not add them into the denominator without a served amount. State the composition and limits alongside affected results. If the served revenue does not match the user's requested definition, keep that comparison or ranking unresolved.

The tools do not supply live or historical prices, market cap, valuation multiples, EPS, dividend yield, order execution, portfolio holdings, saved-research writes or alert delivery. Do not create those capabilities through guesses or unrelated endpoint calls.
