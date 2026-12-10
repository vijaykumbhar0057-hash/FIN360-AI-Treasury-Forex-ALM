SELECT * FROM summary ORDER BY metric;
SELECT month, closing, debt, shortfall FROM cash ORDER BY month;
SELECT shock, unhedged_cost, forward_cost, option_cost FROM hedges ORDER BY shock;
SELECT year, net_cash_lakh, pv_lakh FROM swaps ORDER BY year;
SELECT bucket, liquidity_gap, cumulative_gap, repricing_gap, nii_shock_lakh FROM alm ORDER BY midpoint_years;
SELECT * FROM stress ORDER BY fx_shock;
SELECT status, COUNT(*) AS checks FROM validation GROUP BY status;
