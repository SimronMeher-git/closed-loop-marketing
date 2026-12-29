# Phase 6 — Quarterly account growth and revenue planning
Simron Meher | Independent AI-assisted simulation | Not real advertiser relationships, spend or revenue.

## Decision process
1. Reconcile 52 weekly client ledgers to 598 campaign-week-device rows and four quarterly baselines. Net business revenue = verified attributed net revenue + synthetic other net revenue; marketplace GMV is excluded from commission revenue. This is a reporting identity, not causal attribution.
2. Review historical weeks 6–13 against a fixed run-rate reference from weeks 1–5. This is a retrospective analytic benchmark with no look-ahead into the monitoring window, not an approved historical plan. The proposed 13-week Q1 2027 opening targets are from Phase 2 (+12% media and business net revenue, +15% new customers; +20% media ceiling). No next-quarter actuals exist, so they are null—not zero.
3. Forecast ad-media exposure and advertiser outcomes using Phase 5.1 unverified campaign bounds. Base: last four weeks of campaign spending extrapolated to 13 weeks and clamped to the existing bounds; downside: 90% of base with minimum investment enforced; upside: historical ceiling. Frozen campaigns do not change. For each allocation, use conservative/base/optimistic response functions. Separately estimate other net revenue from the recent four weeks with 90%/100%/110% multipliers. These are judgmental scenarios, not probabilities or causal predictions.
4. Reconcile Python and independent SQLite portfolio aggregation. Annualized four-quarter run-rate is four repeated quarters, **not** a seasonally modelled annual forecast or a committed annual plan.
5. Score observable account health: CAC (20), CPA (15), net ROAS (15), acquisition pace (15), absence of detected tracking issue (15), and downside incremental contribution (20). Thresholds and weights are illustrative, not empirically trained churn scores. No relationship feedback, survey, contract information, or actual churn probabilities are assumed. High retention risk if tracking flags or score below 60. Prioritisation = 100 minus score + 25 times relative downside media exposure + 30 points for critical tracking escalation. Current list ranks HearthLink first even though ModeLane is larger.
6. Size four opportunities per account: retention/repair, existing-product adoption depth, cross-sell/adoption discovery, conditional incremental media. Repair recovery illustration compares the same historical spend in Phase 5.1 unverified versus full hypothetical repair; bundle impact and cost are shown once, not credited to individual actions or added to forecast. Only strict certified growth capacity could be counted as hypothetical media potential; the target gap is deliberately not opportunity value. All four strict plans infeasible, all expansion blocked, qualified pipeline and booked revenue zero.
7. Pipeline stage probabilities (discovery 10%, blocked 0%, qualified 35%, proposal 60%, hypothetical pilot approved 80%, won 100%, lost 0%) are illustrative only. A sandbox stage transition requires explicit evidence checkboxes/flags; no client approval or monetary transaction can be recorded. No bookings, no protected revenue guarantees, no Google recognized-revenue claim. CLI sandbox transition is nonpersistent; real persistence and signed-off governance are future application work.

## Quarterly executive plan
All values INR, rounded. In the base scenario:
- Historical media spend: 8.704 crore; next-quarter target 9.748 crore; forecast 8.668 crore (88.92% attainment, gap 1.080 crore).
- Advertiser business net revenue target 40.307 crore; forecast 34.042 crore (84.46% attainment).
- New customers target 115,424; forecast 93,356 expected (80.88% attainment).
- Downside media exposure 7.971 crore, 73.28 lakh below historical spend. This is modeled scenario exposure, not a contracted retention forecast.
- Downside contribution negative across all four accounts under assumed incrementality; do not push for new spend to close the quota gap. Jointly revisit targets and timelines and pursue profitable repairs, not reactive budget increases.

| Rank | Account | Score | Retention risk | Action |
|---|---|---:|---|---|
| 1 | HearthLink | 65 | High | Reconcile offline bookings and service capacity; measurement hold |
| 2 | Luma Leaf | 65 | Elevated | Mobile checkout and acquisition economics |
| 3 | BrightCourse | 65 | Elevated | Trial-to-paid and creative refresh |
| 4 | ModeLane | 80 | Elevated | Seller feed approval and brand cost; largest absolute downside spend exposure, monitor closely |

### Executive WBR/MBR/QBR operating rhythm
- WBR: marketing + operations + account lead; review actuals, pacing, CAC, net ROAS, new customers, tracking, issue owner and next milestone. Trigger urgent escalation for tracking discrepancy, sharp margin erosion, or critical eligibility failure.
- MBR: sponsor and specialists; review forecast gap, product readiness, planned tests, pipeline stage and cross-functional dependency. Revisit targets if economics do not support growth.
- QBR: sponsor and economic buyer; show business revenue net of commission/returns, attributed versus hypothetical incremental revenue, downside contribution, customer outcomes and mutually acceptable next-quarter plan.
- Agency/implementation partner is a proposed role, never a real partner. Confirm responsibility matrix, access and decision authority with customer. Do not share user-level data without consent and authorized access.

## Discovery questionnaire (use before pitching any product)
1. What growth objective matters most—revenue, contribution margin, paid new customers, market coverage or retention?
2. What are the quarterly and full-year revenue targets? What independent constraints govern budget?
3. Which conversion is actually valuable: fulfilled order, completed booking or first paid subscription?
4. How are refunds, cancellations, discounts, seller take-rate and returns reconciled to net value?
5. What do first-order and 12-month contribution, CAC, payback and repeat-purchase cohorts look like?
6. How are new versus returning customers identified and consent captured?
7. What are the main bottlenecks by customer segment, serviceable geography, device and stage?
8. Which Google Ads products and other channels are live? How do budgets, attribution and audience overlap interact?
9. Are primary conversions deduplicated, matched to CRM and reconciled after conversion lag?
10. What creative, catalog, web/product and operations capacity exists? Who owns fixes?
11. What experiment evidence does Finance require before releasing incremental budget?
12. Who approves campaign spend, measurement access and execution? What cadence, escalation and decision dates are acceptable?
13. What would cause reduced spend or churn? Are there any real contractual commitments, agency dependencies, or upcoming review milestones?
14. What evidence can we use to validate stakeholder satisfaction without assuming survey results?

## Objection-handling playbook
| Objection | Consultative response | Evidence/next step |
|---|---|---|
| “Spend more to close our target gap.” | Agree on growth, but not at any price. | Model marginal CPA, CAC, contribution and test incrementality; CFO signoff. |
| “Our ROAS is already excellent.” | Check net business value, not GMV or last-click inflation. | Reconcile verified order values, returns and commission; design holdout. |
| “We need quick wins, not measurement work.” | Prioritize decisions that are safe with existing signals; unreliable measurement can cause misallocation. | Conversion ID and lag audit; test with agreed acceptance threshold. |
| “PMax will cannibalize Search.” | Distinguish observed overlap from incremental demand; avoid asserting how much cannibalization occurs without evidence. | Account-specific split, brand reporting, controlled test, net profit guardrails. |
| “YouTube is too expensive for conversion.” | Select KPIs for the actual campaign goal; separate direct response from reach. | Creative and reach plan, conversion lag, lift eligibility and guardrails; no budget request yet. |
| “The agency owns everything; why involve Finance?” | Agency expertise and commercial accountability are complementary. | Joint operating session, responsibility matrix, margin and budget approver. |
| “A competitor offers cheaper clicks.” | Compare completed profitable outcomes instead of click costs alone. | Matched CPA, net revenue, acquisition quality and lifetime contribution. |
| “We cannot spend more this quarter.” | Prioritize tracking, creative or feed fixes and reallocation within constraints; defer expansion. | Agree capped test or no-spend decision and review after evidence. |

## Reproduction
Run `python analytics/account_growth.py`, optionally `--account A03` or `--sandbox-transition A01-R:QUALIFIED` (demonstration only; uses hypothetical evidence). Inspect results/account_growth.json and results/account_pipeline.csv. The JSON includes weekly metrics, forecast comparisons, stakeholders, 90-day action plan, commercial pipeline and SQL cross-checks, ready for later UI wiring. Run `python -m unittest discover -s tests -v`.

## Limitations
Health weights and stage probabilities are policy assumptions, not fitted estimates; forecasts inherit synthetic data, model-family assumptions and uncertain incremental fractions; no observed customer feedback, actual retention/churn, actual contractual renewal, future actuals, or live Google billing is available. Scenario forecast is exposure and not a spend recommendation. No live Google Ads integration or external campaign execution. Phase 7 experimental design must validate measurement and assumptions; later interactive application must implement persistent pipeline status with audit, authorization and app-level integration testing.
