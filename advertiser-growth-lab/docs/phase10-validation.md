# Phase 10 — integrated application validation
Date: 29 Dec 2026. Independent synthetic-data dashboard, not an actual advertising or client account.

## Actual executed results
- Python: 268/268 unittest tests passed (256 prior regression cases and 12 new snapshot tests). The 12 checks cover data provenance, source hashes and content, complete 36-case grid, cost-adjusted baseline reconciliation, caps, gate state, every feasible allocation's bounds, recomputed scenario metrics, incremental guardrail, device reference/recent/full reconciliation, proposal flags and account joins.
- JavaScript: 52/52 Node tests passed, covering formatting/null handling, HTML escaping, account links, scoped diagnostics, QBR content and 36 budget/gate combinations. Source files passed Node syntax checking.
- Desktop browser: all 28 account × account-specific screen combinations rendered. Overview rendered. Budget cap/readiness/objective/uncertainty changed, infeasible and actual optimal-grid hypothetical alternatives displayed, and attributed-only warning displayed. Forecast controls produced distinct attainment values. Campaign/rule/time filters, product filter, weekly KPI, review-state persistence/filter, and QBR download event exercised. QBR download payload generation separately covered by Node tests; print dialog and physical PDF export not checked.
- Device funnel: all 12 account × time window combinations rendered after a source fix, with device counts independently reconciled in Python.
- Responsive browser: same-origin test iframes of 390 and 360 CSS pixels (effective content widths 375 and 345 after scrollbar) tested all eight views per width, 16/16 page-level scrollWidth == clientWidth checks. Menu and navigation worked. Tables intentionally have internal horizontal scroll. Physical phone and cross-browser testing not done.
- Final numeric check: all four account-growth and QBR historical spend cards reconciled to the QBR scorecards (8/8 checks). Visible Luma Leaf forecast attainment 80.3%, 89.2%, 89.3% for downside, base, upside respectively.

## Defects found and addressed
1. Reference period device breakdown absent: added actual reference-window aggregation in analytics/measurement.py and reconciled device totals by all periods.
2. Historical spend on growth/QBR read wrong field (missing): changed to reconciled scorecard's historical media spend; verified all four accounts in both screens.
3. Mobile navigation left expanded after route selection; fixed route-change handler. Short mobile select fields truncated labels; single-column control layout below 500px. Narrow-width view checks repeated.
4. Very long solver status text wrapped mid-word; display human-readable 'Optimal (grid)'/'Infeasible' while retaining exact JSON status. Handled null alternatives and undefined differential metrics.
5. Browser extension metadata warnings were observed; those were not application errors. One actual reference-device render error was repaired and the relevant paths rerun.

## Reproduction
Run from module root: python analytics/build_app.py --output app/data.json; python -m unittest discover -s tests -v; node --test app/model.test.mjs; python -m http.server 8000 --directory app.

Manual browser smoke: select each advertiser and visit seven account views; verify name, numbers, no error panel. Compare cost-adjusted optimisation 100% cap/current strict (infeasible) against A01 full hypothetical repair/alternative (optimal grid), and choose conservative/base/optimistic. Select 80% cap, verify ceiling changes. Select tracking gap and campaign; select Search product; compare reference/recent/full device counts; review then filter an advisor action, reload and export notes; download QBR and compare scorecard. At 360 and 390 viewport, open navigation, visit all screens, confirm no page-level horizontal scroll; internal wide tables may scroll.

## Residual limitations
The static site is a frozen versioned data snapshot, rebuilt through the Python scripts, not a hosted Python backend. Only discrete budget multipliers 80%, 90%, 100% of the hard ceiling are available; other values require a new Python solve. A hypothetical repair sensitivity is not approved spend, actual product adoption, or causal uplift. Browser review states are local notes, not the SQLite canonical ledger, and are scoped to the snapshot hash. No actual advertiser experiment, no actual client success, no Google Ads API or live model. Google official source links are retained from prior phases; not re-fetched during this UI integration. Upstream commercial strategy and Amazon Ads projects were not modified or regression-tested this turn. Standalone module regressions passed. Public recruiter share and final independent review still pending.

## Deployment
Owner-private Site deployment succeeded; live URL https://simron-advertiser-growth-lab.annualarmadillo33.chatgpt.site (access policy custom with one allowed user, owner). Static publication source commit 53b329ff7e433d193cbb68ca25f4570c51e9ce4c. Local preview was used for browser QA. Public visibility and upstream GitHub integration not enabled.
