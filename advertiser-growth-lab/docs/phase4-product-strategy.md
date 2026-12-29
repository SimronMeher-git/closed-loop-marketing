# Phase 4 — Google advertising product strategy

## Scope
11 product/tactic definitions; 44 account-product decisions across all four fictional accounts. This is an independent rule-based advisor; not Google account access, a live campaign management tool, or a live AI service. Product capability wording verified against official Google sources on 2026-12-29. The actual account-level product availability, access, policy eligibility, consent, tag setup, and commercial conditions are not verified. Recommendations remain illustrative and require human approval. No action authorizes spending.

## Decision engine
Inputs: Phase 2 campaign/advertiser data; Phase 3 observation-level diagnostic signals. The recent period is weeks 10–13; use summed numerators and denominators. Each decision has an account objective, stage, product fit, commercial problem, quantitative evidence (or explicit null if absent), measurement, KPI, risks, blockers, reason, action, and official source links. The rule engine never reads the injected issue annotations.
- FIX_FIRST: prioritise repair, not expansion.
- HOLD: defer any new/expanded activation until the gate is checked. Historical spend is not a recommendation.
- MAINTAIN: recent synthetic product metrics meet CPA, CAC, net ROAS and positive attributed contribution targets. Keep monitored baseline only; actual activation/approval remains unverified.
- CONDITIONAL_TEST: eligible recent demand/efficiency signal, subject to marginal economics, measurement and human approval; none in current baseline. Tested through counterfactual fixture.
- DISCOVERY: qualify missing business case, configuration and readiness. No sale is committed.
- NOT_FIT: mismatch with scenario objective, such as physical catalog Shopping for services/subscriptions.

Tracking failure is account-wide expansion hold; feed failure prevents Shopping expansion and prompts PMax feed-link verification; mobile/friction, trial conversion, brand CPC and creative signals gate affected products. All activation is set false, including for MAINTAIN. An awareness product is not deemed ineffective merely for missing direct conversion thresholds; it is held for missing appropriate reach/lift economics. Rules are conservative and heuristic, not Google policies or an independent guarantee.

## Account-specific sequencing
1. Luma Leaf: mobile checkout issue across Search, Shopping, and PMax → diagnose and test mobile fix; audit Search generic budget loss after repair → conditional incremental demand test if marginal CPA/CAC/net ROAS pass; NCA lifecycle goal only after customer definition and tag/list eligibility. Maintain separation of existing and new-buyer value.
2. ModeLane: Shopping feed approval repair and brand cost review → confirm PMax feed linkage and value signals using commission, not GMV → monitor Demand Gen baseline (recent verified CPA ₹442.09, CAC ₹505.80, net ROAS 1.9227, attributed contribution after media ₹443,806) → evaluate marginal scale only after measurement and controlled validation. Demand Gen MAINTAIN does not authorize budget increase.
3. HearthLink: GA4/Ads/CRM final paid-job reconciliation and PMax measurement repair → search query and geographic serviceability investigation → controlled scaling only when tracking gap ≤5% and booking economics clear target. No Shopping for non-catalog service case.
4. BrightCourse: refresh YouTube creative, diagnose subscription trial-to-paid across PMax/Search/Demand Gen → measure initial paid invoice and cohort value → test only after tracking and funnel recovery. Do not estimate video lift from click attribution; test reach/lift if eligible.

## Product nuances
- Search captures search intent; Shopping uses Merchant Center product data. PMax is goal-based across inventory and complements Search. PMax audience signals are inputs, not strict audience targeting. Avoid overlapping inventory and double-counting outcomes.
- YouTube Video is a goal/format-specific campaign strategy; Demand Gen supports visually engaging consideration/action and GDN inventory. Use outcome and design appropriate to objective; do not promise Brand/Conversion Lift availability.
- Google is phasing legacy standalone Display into Demand Gen, with June 2026 migration tool rollout and subsequent transition milestones described as coming later in official documentation. Do not assume all accounts can migrate now or that standalone campaign creation is available. Check actual account. Migrated campaigns cannot be reverted via the migration tool; avoid migration during an active lift study. Display is a legacy historical line, not an additional new Demand Gen spend allocation.
- Remarketing and NCA lifecycle goals are tactics/features, not independent spend channels. Audience consent, data policy, size, sharing access, account compliance, supported modes and geography must be verified before use. The candidate should explain eligibility rather than recite universal thresholds. Customer Match may be subject to different permissions by use case.
- DV360 and SA360 are enterprise management tools, not additive independent media channels. Confirm publisher/deal needs or multi-engine complexity, commercial access, fees, supported features and operational owner. No evidence currently supports buying them for these accounts. Any future scenario must include platform costs without duplicating underlying media budgets.
- GA4 events can be marked key events; suitable key events may be used to create Google Ads conversions. Validate primary versus secondary action choices, duplication, value and currency. Attribution does not prove causation. Enhanced conversions for leads can supplement offline attribution. Official guidance indicates 2026 transition of offline/enhanced leads upload toward Data Manager API, with legacy access exceptions; confirm current supported route per account, never claim live integration.

## Source register
See analytics/product_catalog.py and results/product_catalog.json for product-level official source URLs. Important update references: https://support.google.com/google-ads/answer/17051545 and https://support.google.com/google-ads/answer/15713840. Measurement lift documentation: https://support.google.com/google-ads/answer/16104408. These sources support capabilities and limitations, not the simulation's chosen thresholds or projections.

## Actual result
44 decisions: 12 FIX_FIRST, 17 HOLD, 12 DISCOVERY, 1 MAINTAIN, 2 NOT_FIT, 0 CONDITIONAL_TEST. 23 new test methods passed; 67 cumulative. No actual live campaign eligibility/access is checked. No additional spend recommendation; testable activation and optimisation are later phases. At current readiness, a budget optimiser must differentiate observed-status quo vs explicitly counterfactual post-remediation scenarios. Budget ceilings are never obligations.
