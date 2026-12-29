# Advertiser Growth & Account Strategy Lab
**Simron Meher — independent AI-assisted portfolio simulation.** Not affiliated with Google; no real customer or account revenue implied.

## Business problem
Four fictional advertisers face different growth blockers: D2C mobile checkout, marketplace product feed, services conversion reconciliation, subscription trial activation. This case asks how an account manager could diagnose performance, prioritize product adoption and plan sustainable growth alongside advertising revenue targets.

## What was implemented
- Python/SQLite analytics over 598 synthetic campaign-week-device records, 23 campaigns, 4 advertiser ledgers.
- 44 account-product decisions with explicit business rationale, measurement, eligibility and risk; 24 evidence-linked rule-based advisor actions.
- 36 constrained budget/gate cases with conservative/base/optimistic sensitivity, including infeasibility; explicit difference between attributed and hypothetical incremental results.
- Four 90-day joint growth plans and QBRs; eight proposed, unexecuted experiments; eight interactive application views.
- 268 Python and 52 JS checks rerun; 111 separate arithmetic checks, overlapping the test scope; byte-identical snapshot rebuild. No external data validation or actual campaign execution.

## Key decision
₹8.70 Cr historical synthetic advertising spend; the following quarter base exposure ₹8.67 Cr vs ₹9.75 Cr target. Every strict model is infeasible. No incremental spending is authorized. Luma Leaf's hypothetical repair/alternative produces a base-case ₹9.50L incremental contribution improvement compared with same-mode model baseline, but conservative contribution is only ₹1,286 and its acquisition target is missed. Repair, validate, reforecast, then consider qualified expansion. No causal uplift asserted.

## How to review
Run python analytics/build_app.py --output app/data.json; then python -m http.server 8000 --directory app. Use the controls to explore diagnoses, budgets, measurement, advisor and QBR. See README and final review for limitations, methods and tests.
