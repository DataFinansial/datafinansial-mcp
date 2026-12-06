# DataFinansial MCP — Indonesia Stock Exchange (IDX / BEI) Financial Statements

Hosted, read-only **Model Context Protocol (MCP)** server and portable agent plugin for **Indonesian public company financial statements (IDX / BEI)** with source-page PDF provenance.

Connect **Claude**, **ChatGPT**, **Claude Code**, **Cursor**, or any MCP-compatible client directly to official IDX financial statement figures — preserving original currency (IDR / USD), printed scale, accounting basis (consolidated vs. single-entity), and annual / YTD / single-quarter period semantics.

- **Website:** https://datafinansial.com
- **MCP Endpoint:** `https://mcp.datafinansial.com/mcp` (`streamable-http`, server `v2.1.0`)
- **Documentation:** https://datafinansial.com/developers/mcp
- **Server Card:** https://mcp.datafinansial.com/.well-known/mcp/server-card.json
- **OAuth Metadata:** https://mcp.datafinansial.com/.well-known/oauth-protected-resource/mcp
- **Pricing:** Free with a DataFinansial account under fair-use rate limits. No paid subscription tier.

---

## Quickstart

### 1. Claude.ai & ChatGPT (OAuth 2.1 remote connector)

- **Claude.ai:** Open **Settings → Connectors → Add custom connector**, enter `https://mcp.datafinansial.com/mcp`, and sign in with your DataFinansial account.
- **ChatGPT:** Add a custom remote MCP connector pointing to `https://mcp.datafinansial.com/mcp` and complete OAuth 2.1 consent.

OAuth 2.1 metadata is auto-discovered via `/.well-known/oauth-protected-resource/mcp` (scope `email`).

### 2. Claude Code (CLI)

```sh
claude mcp add --transport http datafinansial https://mcp.datafinansial.com/mcp
```

### 3. Cursor & Personal Access Token (PAT) clients

Create a Personal Access Token from [datafinansial.com/account](https://datafinansial.com/account), then add to `.cursor/mcp.json` (or your MCP client config):

```json
{
  "mcpServers": {
    "datafinansial": {
      "url": "https://mcp.datafinansial.com/mcp",
      "headers": {
        "Authorization": "Bearer <DATAFINANSIAL_PAT>"
      }
    }
  }
}
```

---

## Available Tools (12 Read-Only Tools)

| Tool | Purpose |
| --- | --- |
| `search_companies` | Resolve IDX companies by ticker, legal name, or partial query |
| `list_companies` | List covered issuers with sector and filing filters |
| `get_company_overview` | Company profile, latest reporting snapshots, and coverage summary |
| `search_reports` | Find annual (`fy`) and interim (`q1`, `q2`, `q3`) financial statements and annual reports |
| `get_report` | Retrieve canonical core concepts for a single report |
| `get_report_line_items` | Read printed statement rows outside the 21 canonical concepts |
| `get_metric_series` | Historical metric series (up to 30 annual or 40 quarterly periods) with currency/scale metadata |
| `compare_companies` | Side-by-side comparison (up to 5 issuers × 5 metrics × 4 periods) |
| `screen_companies` | Screen covered IDX issuers by reported metrics or calculated ratios (up to 200 rows) |
| `get_data_quality` | Inspect period coverage, missing periods, restatements, and data notes |
| `get_fact_provenance` | Check statement row labels, period columns, and PDF text layer for up to 25 facts |
| `get_source_page` | Inspect the PDF text layer and OCR text of a specific source report page |

### Portable Agent Skills (`v0.1.15`)

This repository also ships the portable Agent Plugins package (`plugin.json`, `mcp.json`, `skills/`, `references/`, `assets/`):

| Skill | Use |
| --- | --- |
| `issuer-research` | One issuer's trends, available filings, and statement questions |
| `compare-idx-companies` | Named shortlist comparison on shared reporting periods |
| `screen-idx-fundamentals` | Fundamental screen over covered IDX issuers |
| `verify-financial-evidence` | Audit a quoted figure against its printed statement row and source PDF page |

Validate or package locally:

```sh
uv run python scripts/validate.py
uv run python scripts/test_package.py
uv run python scripts/build.py --output datafinansial-0.1.15.zip
```

---

## Example Prompts

- *"Compare BBCA, BBRI, BMRI, BBNI, and BBTN across revenue, net income, and operating cash flow for the last five annual periods. Include reporting currency, scale, and the source document and PDF page for every figure."*
- *"Bagaimana tren pendapatan dan laba bersih TLKM selama 5 tahun terakhir? Sertakan tautan halaman sumber dan jelaskan jika ada penyajian kembali."*
- *"Screen covered IDX companies for FY2024 net margin > 15% and positive operating cash flow, showing the formula and input fact IDs for each calculated ratio."*

---

## Data Scope

- **Served:** Official Indonesian Stock Exchange (IDX / BEI) financial statement metrics (21 core reported concepts + printed statement line items), calculated ratios/margins/growth with formulas and input fact IDs, and direct source PDF page provenance.
- **Not served:** Stock prices, market capitalization, price-based valuation ratios (P/E, P/B, EV/EBITDA, dividend yield), EPS, trading/broker data, or public REST API endpoints.
- **Web alternative for spreadsheets:** Multi-company comparison and exact-decimal CSV export for Excel is available free at [datafinansial.com/model-perusahaan](https://datafinansial.com/model-perusahaan).

---

## Panduan Singkat (Bahasa Indonesia)

**DataFinansial MCP** adalah server MCP gratis untuk mengakses laporan keuangan perusahaan publik Indonesia (BEI / IDX) langsung dari Claude, ChatGPT, atau Cursor, lengkap dengan tautan halaman PDF sumber, mata uang asli (IDR/USD), skala tercetak, serta pemisahan periode tahun buku (FY), kumulatif (YTD), dan satu kuartal.

- Alamat server: `https://mcp.datafinansial.com/mcp`
- Autentikasi: OAuth 2.1 (untuk konektor remote Claude.ai dan ChatGPT) atau Personal Access Token dari [datafinansial.com/account](https://datafinansial.com/account)
- Panduan lengkap: [datafinansial.com/developers/mcp](https://datafinansial.com/developers/mcp)
