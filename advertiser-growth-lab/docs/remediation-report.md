# Phases 1–5 revised checkpoint — audit and remediation

Independent AI-assisted portfolio simulation. All advertiser records, spend, targets, cohort forecasts and budget response curves are illustrative. This checkpoint is private and has not modified the existing portfolio.

| Phase | Remediation | Evidence |
|---|---|---|
| 1 | Explicit role-to-evidence map and acceptance gates; differentiated positioning as advertiser growth account management | jd-evidence-matrix.md |
| 2 | 2,392 geo/intent subsegments reconcile exactly to 598 campaign-week-device rows; 12-month contribution/payback model; external aggregate public benchmark | synthetic_segment_breakdown.csv, cohort_economics.json, public_benchmark.json |
| 3 | Fail-closed data quality at input boundaries; explicit unconfirmed root-cause hypotheses; repeated synthetic stress checks and opposite-direction tracking discrepancy test | data_quality.py, diagnostic_stress.json, tests/test_remediation.py |
| 4 | 23 campaign-level implementation proposals with ad group/asset/feed structure, conversion goals, controls, creative, cadence and source links | campaign_blueprints.json |
| 5 | Cost-adjusted profitability, selectable hypothetical repair gates, synthetic response-curve fit with held-out spend levels, conservative uncertainty and explicit infeasibility | response_calibration.json, cost_adjusted_plans.json |

## Executed validation
120/120 unittest checks pass (see remediation-validation.txt); earlier checkpoint had 94 tests. These are functional and synthetic analytical tests, not real-world performance or independent field validation. Diagnostic fixed-seed result: 172 detected of 176 injected issues, zero false positives, four missed labels. Across ten additional synthetic seeds, mean precision 99.94%, mean recall 97.78%. The latter uses the same generator family, so external generalization is not established.

Response calibration: 23 simulated curves, disjoint spend-level holdout, mean holdout MAPE 1.77%. This tests recovery of the assumed model family, not accuracy of real Google campaign response. Public Criteo aggregate: control visit rate 3.8201%, assigned treatment visit rate 4.8543%, difference 1.0342 percentage points. Assignment to eligibility is not exposure or a purchase outcome. Source counts were published in the scikit-uplift tutorial; raw records were not downloaded, and the benchmark was not used to calibrate fictional accounts. The draft query against the public GA4 sample is not executed.

## Commercial results
Twelve scenarios (four accounts × unverified, selective repair pilot, hypothetical all nonlegacy campaign repair). Strict growth plan infeasible for every account in every scenario. Only A01's hypothetical broad repair offers a grid-optimal maximum-attainable-acquisition fallback, not a target-achieving or approved plan. This alternative assumes INR 14,047,000 quarterly ad spend, INR 600,000 remediation cost, 15,844 attributed new customers in the base case and INR 887 modeled media CAC. Conservative hypothetical incremental contribution is just INR 1,286, after media and repair costs; no headroom to support actual approval. The real gates remain UNVERIFIED and spend_authorized is false. Hypothetical attribution/incrementality factors are assumed, not measured causal effects. The costs and curves are synthetic; shared tracking repair charged once; other shared costs may be overestimated by conservative campaign-level charging.

## Remaining material gaps
- Archived/indexed requisition evidence is not a currently active Google listing; actual comparable employee profiles not benchmarked.
- No authorized real campaign exports or independently ingested public row-level campaign data; no real audience cohorts. 13-week history only; generated segmentation and modeled cohorts do not replace history.
- No empirical dose-response estimates, cross-channel interaction model or causal incremental fractions. Proposed GA4 BigQuery case not executed. Synthetic stress test still shares generator assumptions; diagnostic misses remain.
- Campaign blueprints are proposals; actual platform availability, account eligibility, policy, consent, creative assets and live conversions must be verified before implementation.
- Account management tracker, experimentation workflow, interactive web app, AI decision layer, QBRs and app/mobile/regression validation are outstanding later phases.
- Existing GitHub module was not altered; full integration regression testing has not been run. No live Ads API, live campaign execution or LLM integration.

Decision: proceed privately into Phase 6; NO-GO for recruiter-facing publication until later deliverables and checks are complete. No CV outcome claims authorized.
