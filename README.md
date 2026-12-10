# FIN360 AI — Module 4 | Treasury, Forex, Derivatives & ALM

Educational financial analytics platform | Vijay Kumbhar | Fixed historical market-data snapshot

## Purpose
Connect treasury cash planning, currency exposure and hedging, derivatives pricing, fixed income and bank asset-liability risk to a reproducible Excel/Python/SQL/Power BI workflow. Corporate cash, FX hedge, swaps, bond and ALM are **separate hypothetical case studies**, not one institution's positions. Do not aggregate their stress losses.

## Research coverage
| Stage | Implementation |
|---|---|
| 1 | 42 FRED monthly USD/INR averages (Jan 2023–Jun 2026); four RBI repo decisions in 2025; provenance and log-volatility |
| 2 | 12-month cash forecast, revolving funding, interest, repayment and minimum liquidity control |
| 3 | Signed USD receivables and payables; natural netting within matching tenor; net payable and residual risk |
| 4 | Covered interest parity, partial forward hedge and terminal cost scenarios |
| 5 | Illustrative currency futures hedge, contract rounding, initial margin, stepwise MTM |
| 6 | Garman–Kohlhagen (currency Black–Scholes) and 100-step CRR European call/put trees |
| 7 | Delta, gamma, vega, theta and domestic rho; premium-funded call hedge |
| 8 | Flat-curve INR pay-fixed swap and separate cross-currency receive-USD/pay-INR swap |
| 9 | Fixed-coupon bond PV, duration, convexity and DV01 |
| 10 | Contractual cash maturity gaps, separate rate-sensitive balances, timed NII and simplified EVE |
| 11 | Joint FX/rate stress, historical residual FX VaR and Expected Shortfall |
| 12 | Excel master, Python, SQLite, seven SQL reports, offline dashboard, native PBIP definitions, modern launcher catalog and source-only GitHub preparation |

## Key default outputs
- Historical June 2026 monthly average: 94.9600 INR/USD; annualised monthly log volatility 2.4885% (monthly averages smooth daily risk).
- Net payable USD 500,000; illustrative 80% forward hedge = USD 400,000; residual USD 100,000.
- Six-month model forward: INR 95.9144/USD; call premium INR 3.0803/USD (assumed 10% volatility); CRR call 3.0752.
- Peak revolving debt: INR 46.2315 lakh; no minimum-cash shortfall in default forecast.
- Bond value: INR 97.9771 lakh per INR 100 lakh face; DV01 INR 0.039921 lakh/bp.
- +100bp ALM timed NII change: INR -0.80 lakh; simplified EVE change: INR -3.1779 lakh.
- Historical residual monthly FX VaR / ES (95%): INR 1.3981 / 2.0465 lakh, only 41 changes in monthly averages.

## Architecture
```mermaid
flowchart TD
  A[Published historical FX and policy decisions] --> C[Python validation and pricing]
  B[Explicit illustrative inputs] --> C
  A --> E[Independent Excel formulas]
  B --> E
  C --> D[CSV and SQLite]
  D --> F[Offline dashboard]
  D --> G[Native Power BI project]
  D --> H[SQL reports]
  E --> I[Cached default reconciliation]
  C --> I
```

## Run the full local package (Windows)
From the extracted `C:\FIN360_AI\FIN360_Module4_Final` folder: `START_FIN360_M4.bat`. It runs the pipeline, tests, SQL reports, workbook verification, creates the Power BI project (if not already present), registers Module 4 in the modern launcher and prepares a source-only GitHub portfolio. It attempts to open Power BI. See `docs/INSTALL.md` for exact extraction and local manual checks. No pip packages, API keys, passwords or Internet calls are required by the pipeline. Run `OPEN_DASHBOARD.bat` for the offline dashboard. `python pipeline.py` regenerates CSV and SQLite outputs. All connections close explicitly.

## Data provenance and units
FRED series EXINUS: https://fred.stlouisfed.org/data/EXINUS (Federal Reserve G.5, monthly average INR per USD). The sample is fixed, not live. RBI links are in `data/repo.csv`. These four decisions are not a continuous daily repo series. Assumptions are in `data/config.json`; synthetic receipts/payments in `data/cash.csv`, ALM positions in `data/alm.csv`. No confidential internship or bank data is used. All model amounts in INR lakh unless explicitly labeled USD, INR per USD, INR, rates, bp or years. One lakh = 100,000 INR.

## Validation
44 implementation checks, 28 automated tests, 90 Excel default snapshot comparisons, 18 worksheets and 10,970 formulas. Static PBIP field/position checks: 16 tables, 47 measures, 8 pages and 48 visuals. Linux tests are not native Windows/Excel/Power BI execution. No independent financial audit or regulatory approval.

## Limitations
The treasury balance sheet, derivatives, cash forecasts, discount rates, volatility and shock assumptions are hypothetical. Monthly averages are not settlement prices, tradable quotes or suitable daily VaR data. Repo is not a discount curve. Simple no-arbitrage forward/futures pricing ignores basis, bid/ask, collateral and funding frictions; the futures path is constructed and does not include variation-margin funding or forced liquidation. European options assume constant rates/volatility and no smile; the binomial sheet uses a fixed 100-step grid. Swaps omit collateral, multi-curve and counterparty credit adjustments. ALM uses simplified one-year NII and bucket-midpoint EVE proxies, not regulatory IRRBB/LCR/NSFR or actual bank results. No hedge-accounting qualification is asserted. Excel rows for the 5-year bond and 3-year swaps are fixed to the default horizon; do not change the maturity/step counts in Excel without rebuilding the corresponding schedules. Stress grid is fixed at the default shocks; the config `stress_fx_pct` records the default 10% scenario scale. Python, Excel and Power BI do not automatically synchronize edited assumptions; rerun and reconcile after any change. The shipped workbook validation compares the original default snapshot. Native Power BI rendering, DAX evaluation and refresh require the local Windows application. Source-only public portfolio is not standalone.

## Career use
See `docs/LEARNING_GUIDE.md` for calculations and `docs/INTERVIEW.md` for CV content, a demo script and interview questions. Use only skills you can explain and reproduce; credit AI-assisted development honestly.

## Public portfolio scope
Source-only research portfolio. Market data, input files, workbook, databases and outputs are deliberately omitted. Run the full local installation package for reproduction. Power BI refresh requires local analytical CSVs.

<!-- FIN360-M4-POWERBI-GALLERY:START -->
## Actual Power BI report gallery

Eight pages exported from the locally opened Module 4 Power BI report after correcting the DAX naming conflicts. Historical market observations are separate from illustrative positions and pricing assumptions. Some long axis labels and scrollable tables are truncated in the original PDF; the images preserve the export without changing results.

### 1. Market Data & Governance

42 monthly observations; June 2026 average 94.9600 INR/USD; annualised log volatility 2.49%.

![Market Data & Governance](docs/screenshots/powerbi.png)

### 2. Treasury Cash Forecasting

Peak revolving debt INR 46.23 lakh; maximum cash shortfall zero.

![Treasury Cash Forecasting](docs/screenshots/powerbi-cash-forecast.png)

### 3. FX Exposure & Hedging

Hypothetical USD 500,000 net payable, USD 400,000 hedged; model forward 95.9144 INR/USD.

![FX Exposure & Hedging](docs/screenshots/powerbi-fx-hedging.png)

### 4. Futures & Options

GK call 3.0803 and put 2.1929 INR/USD; 100-step CRR call 3.0752.

![Futures & Options](docs/screenshots/powerbi-futures-options.png)

### 5. Swaps & Bond Valuation

Bond value INR 97.9771 lakh; IRS and CCS present values are separate hypothetical cases.

![Swaps & Bond Valuation](docs/screenshots/powerbi-swaps-bonds.png)

### 6. ALM & Interest Rate Risk

Default +100 bp timed NII change -0.80 lakh; simplified EVE proxy -3.18 lakh.

![ALM & Interest Rate Risk](docs/screenshots/powerbi-alm.png)

### 7. Stress Testing & FX Tail Risk

Residual FX VaR 1.40 lakh and ES 2.05 lakh; separate stress cases are not additive.

![Stress Testing & FX Tail Risk](docs/screenshots/powerbi-stress-risk.png)

### 8. Validation & Assumptions

44 implementation checks passed; zero failed. Pricing assumptions are illustrative.

![Validation & Assumptions](docs/screenshots/powerbi-validation.png)

<!-- FIN360-M4-POWERBI-GALLERY:END -->
