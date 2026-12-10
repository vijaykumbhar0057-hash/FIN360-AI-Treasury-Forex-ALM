# Module 4 | CV and interview preparation

## CV content (use only after practising)
**FIN360 AI – Treasury, Forex, Derivatives & ALM Analytics**
- Modelled cash-flow forecasting, funding requirements and foreign exchange exposure using verified historical USD/INR data and hypothetical treasury positions.
- Evaluated forward, futures and option hedges, Garman–Kohlhagen and binomial pricing, option Greeks and swap cash flows.
- Analysed bond duration, DV01, liquidity and repricing gaps, NII/EVE sensitivity and historical FX tail risk.
- Implemented AI-assisted Excel, Python and SQL analytics with automated checks and reconciliation; prepared Power BI dashboards. (Say “published Power BI dashboards” only after opening and exporting the native report.)

## 60-second introduction
Good morning. I am Vijay Kumbhar, pursuing management studies in Finance at Welingkar, with an engineering background. During my treasury and forex internship I gained exposure to SAP FX revaluation, financial modelling and MIS reporting. To strengthen these skills, I implemented the FIN360 AI research portfolio with AI-assisted guidance. Module 4 connects cash forecasting, FX exposure, derivative pricing, bond risk and ALM using historical exchange-rate data and transparent hypothetical assumptions. I can demonstrate the calculations, explain the limitations and show how Excel, Python and SQL support the analytical workflow. I am looking to apply these skills in a finance role while learning real treasury processes.

## Interview questions and cross-questions
1. What does treasury do? Manages cash, liquidity, funding and market exposures. Cross: Is it just trading? No; risk limits, settlement, cash availability and controls are core functions.
2. What is USD/INR? INR per USD. Cross: Does a rise benefit all companies? No, USD payables become costlier; USD receivables may gain, depending on offsets.
3. Why monthly average data? Verified, reproducible historical foundation. Cross: Is it tradable? No, it is an average, not a quote or settlement rate.
4. Repo vs discount curve? Repo is policy rate; pricing needs appropriate maturity-specific market curves and conventions. Cross: Did you use RBI repo to price? No; separately assumed flat curves.
5. What is minimum cash balance? Internal liquidity buffer. Cross: What if borrowing limit reached? Shortfall flagged, financing plan reassessed; no automatic credit approval.
6. Explain cash forecast results. Peak debt 46.23 lakh within hypothetical 100 lakh facility. Cross: Is this a real company's forecast? No; illustrative receipts and payments.
7. What is natural hedge? Match collectible currency cash inflows and outflows at compatible dates. Cross: Why not net unrelated maturities? Timing/credit risk could leave temporary exposure.
8. Gross vs net exposure? Gross 2.5m USD flows; signed net -500k USD. Cross: How much remains after 80% hedge? 100k USD payable.
9. Why forward premium? Difference between domestic and foreign rates under covered parity. Cross: Is forward a forecast? No, it is a no-arbitrage price under assumptions.
10. How does forward hedge work? Fix rate on 400k USD, remaining 100k settles at spot. Cross: At 104.456? Partial forward cost 488.11 lakh versus 522.28 unhedged.
11. Why can a forward create opportunity loss? Locked rate sacrifices favorable FX moves. Cross: Can one avoid that? Options retain upside but cost premium.
12. Forward vs futures? OTC tailored contract vs standardized exchange-traded, MTM. Cross: What if futures move adversely before maturity? Variation margin can require cash even if underlying hedge economically offsets later.
13. What is basis risk? Difference between hedge instrument and underlying prices. Cross: Model limitation? Assumed zero terminal basis, not guaranteed.
14. Define call and put. Right to buy/sell currency. Cross: Which hedges payable? Long call on USD; receivable may use USD put.
15. Black–Scholes assumptions? European exercise, constant vol/rates, frictionless model. Cross: Why GK? Currency foreign rate acts like continuous yield.
16. Put-call parity? C-P = discounted spot - discounted strike. Cross: Why test? Internal no-arbitrage consistency under assumptions.
17. What is CRR? Recombining binomial lattice; risk-neutral weighted discounted payoff. Cross: Why use risk-neutral p? Prices under no-arbitrage, not actual event probability.
18. Explain delta. Local option price sensitivity to spot. Cross: Does delta stay constant? No; gamma measures change in delta.
19. What is vega? Price sensitivity to volatility. Cross: How quoted? Here INR/USD for +1 percentage point volatility.
20. What is theta? Local sensitivity to passage of time, all else fixed. Cross: Is it always negative? Not for all options/conditions; model call theta here negative.
21. What is rho? Sensitivity to rate. Cross: Which rate? Domestic rho here, foreign rate has a separate sensitivity.
22. Explain swap. Exchange cash flows without exchanging IRS principal. Cross: Why pay fixed? Lock borrowing-cost exposure where floating debt and swap match.
23. CCS vs IRS? CCS different currencies, often exchanges notionals. Cross: Why discount separately? Currency-specific curves; spot converts PVs under simplified assumptions.
24. Bond price vs yield? Inverse relation for positive cash flows. Cross: Why price below par? 7% coupon below 7.5% YTM.
25. Duration vs DV01? Duration is relative sensitivity; DV01 money sensitivity for 1 bp. Cross: Project DV01? 0.039921 lakh, about INR 3,992.
26. Why convexity? Captures curvature missed by linear duration. Cross: Is approximation exact? No, use full repricing for large shocks.
27. Liquidity gap vs repricing gap? Cash maturities vs interest-rate resets. Cross: Can they have different signs? Yes, a loan reprices before principal maturity.
28. NII and EVE? Short-horizon earnings vs PV of net cash flows. Cross: Why can both react differently? Timing and sensitivity differ.
29. Does negative NII shock indicate loss of principal? No; projected net interest income change under assumptions.
30. Is ALM compliant with RBI IRRBB? No claim; simplified educational approximation, not bank-specific regulatory calculation.
31. VaR vs ES? Quantile vs mean worst tail. Cross: Is 95% VaR maximum loss? No. ES estimates tail severity, neither guarantees a bound.
32. Why not use all market data for production? 41 changes from monthly averages; cannot capture daily tail reliably. Cross: What would improve it? Longer daily settlement series, exposure paths and independent testing.
33. Why not sum stress losses? They represent separate hypothetical books; no aggregation justification.
34. How did you test? Unit tests, identity/finite-difference checks, cached Excel comparisons and SQLite deletion/recreation. Cross: Is a passed test financial audit? No.
35. Why use AI? Assisted implementation and debugging. I executed workflows and practised concepts. Cross: Can you derive forward? Yes, compare domestic borrowing vs foreign investment for matching delivery, using the no-arbitrage formula.
36. Why hire you? Finance education, internship exposure and reproducible analytical practice. I can explain assumptions and limits and learn institution-specific procedures.

## Five-minute live demo
0:00–0:40 market data and assumptions; explain monthly average vs trade rate. 0:40–1:20 cash forecast and funding peak. 1:20–2:10 exposure and forward/option cost scenarios. 2:10–3:00 futures, call/put tree and Greeks. 3:00–3:45 swaps and bond DV01. 3:45–4:30 liquidity and rate gaps, VaR/ES. 4:30–5:00 validation and limitations. Show actual workbook cells and dashboard, not claims of a live treasury system.
