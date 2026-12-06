---
name: compare-idx-companies
description: Compare fundamentals for a named shortlist of IDX issuers through your own platform-managed DataFinansial account connection, with a shared reporting period and checked calculation inputs. Use only for named IDX company comparisons; clearly foreign issuers are outside this workflow. Use screening for open universe searches and issuer research for one-company trends.
---

# Compare IDX companies

Produce a comparable, sourced table for the user's named issuers. Read [financial semantics](references/financial-semantics.md), [evidence verification](references/evidence-verification.md), and, when a tool fails, [access and recovery](references/access-and-recovery.md).

Before research calls, check whether the named companies are IDX issuers. For clearly foreign issuers, explain DataFinansial's IDX coverage and stop without catalog probes or financial queries. Do not search alternative spellings or foreign exchange tickers to confirm a clear coverage mismatch, and do not substitute an Indonesian fuzzy match. Use `search_companies` only when an issuer's identity or IDX listing is genuinely ambiguous.

1. Resolve ambiguous issuer names through `search_companies` and retain the named shortlist. If metrics are unspecified, choose a compact set relevant to the question, generally two or three annual metrics, and say which ones. Do not add peers without a research reason or imply a sector taxonomy that the server does not provide.
2. Check `get_data_quality` for each issuer. Use the explicit requested period. If unspecified, select the newest common annual period with coverage for the requested concepts and state it. If no common period exists, show the gaps or obtain a material clarification. Each issuer's `latest_fy` is a different-period view and cannot establish a common-year ranking.
3. Call `compare_companies` with explicit `periods`, such as `["2024-fy"]`. Each call permits at most five issuers, five metrics, four periods, and 100 cells. Batch larger user lists without changing period, metric definition, basis or currency policy. Keep missing cells and their `empty_reason`; do not silently move one company to another year.
4. Check accounting basis, currency, period semantics and ratio definitions before comparing. Do not rank absolute IDR and USD values together or convert currencies without a sourced conversion method. Decimal ratios are percentages only when the metric is a percentage: `0.15` net margin is 15%; `1.5` liabilities-to-equity is 1.5×. Total liabilities are not interest-bearing debt.
5. Verify all displayed canonical values and each calculated metric's input lineage through deduplicated `get_fact_provenance` batches of at most 25 IDs. Read `get_source_page` for review flags or ambiguous statement columns. Report a calculated ratio as `calculated: true` with its formula and inputs, not as a reported figure. Never repair a sanity withhold by ignoring its compatibility failure.

Lead with the findings the comparable evidence supports. The table needs issuer, common period, selected metrics, currency or formula, and evidence status with clickable source-page links from the returned citations. Bare page numbers are insufficient for the reader to inspect the comparison. Link each displayed canonical value and every operand of a displayed ratio; shared pages can use one clearly mapped citation rather than repeated links. If a citation is unavailable, say so alongside the affected figure.

State differences in basis or coverage alongside affected cells. Disclose unresolved material `quality_warnings` from the displayed facts, calculations or issuer-quality response in plain language alongside the affected figures. Matching printed operands does not clear an unresolved statement-level check, such as a balance identity gap; distinguish the checked amounts from that remaining limitation. Explain ROE/ROA averaging and interim annualization convention when present. A ranking is descriptive for the chosen period and criteria; it does not establish investment suitability.

Explain each material flag in the answer's language; a raw token alone is insufficient. For `audit_status_unknown`, say that the stored evidence does not establish audit status, without calling the fact audited or unaudited.

Examples:

- “Bandingkan BBCA dan BMRI pada FY2024: laba bersih dan ROE.” → one explicit year, checked net income and equity inputs, defined ROE, source links and visible gaps.
- “Which of TLKM and ISAT converted more profit into operating cash flow in the latest common annual year?” → select a common supported year, compare the requested concepts, and clearly define any additional calculation.
