# Client-ready account strategy memos — fictional advertisers
**Independent portfolio simulation, not client communications or implemented advice.** Each plan contains proposed work; no spend is authorized, no real client has approved it, no results have been achieved. Overlapping CVR-recovery sensitivities are not additive.
Snapshot: ace28e6d3d4fa6214a8ca0566ce13a5fe2f7b990332f74d606e82a0c28dd29ee

## HearthLink (fictional) — priority 1
Objective: Increase qualified demand in serviceable cities
**Commercial stance:** HOLD_INCREMENTAL_MEDIA. Base modeled media target gap ₹-17.83L; downside hypothetical contribution ₹-65.36L. Actual relationship health is unassessed.
**Sponsor:** Marketing head (illustrative role). Keep client economics and verified outcomes ahead of media quota; consult owner and review at WBR/MBR/QBR.

### 1. Conversion tracking discrepancies
**Action ID:** A03-TRACKING-GAP · Tier 0 · REPAIR · Owner: Measurement and Search specialists · Review by day 7
**Why:** Reported conversions materially diverge from verified synthetic booking records.
**Proposed action:** Reconcile IDs and import status; prevent scaling on unreliable signals; validate a test conversion. Confirm the symptom before testing; preserve existing spend controls.
**Success criterion:** Absolute reported-to-verified gap ≤5% in matched cohort after attribution lag.
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹14.57L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Acceptance threshold, not forecast:** Absolute reported vs verified conversion gap in affected campaigns: current 24.02%, at most 5.00%.
**Product:** GA4 / conversion measurement · FIX_FIRST · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/row_findings.json` / `{'account': 'A03', 'rule': 'tracking_gap', 'weeks': [10, 13]}` / flag_count: 8
- Evidence: `results/row_findings.json` / `{'campaign': 'A03-C03', 'week': 13, 'device': 'desktop', 'rule': 'tracking_gap'}` / signals: {"relative_gap": -0.23655913978494625, "reported": 71.0, "verified": 93.0}
- Evidence: `results/row_findings.json` / `{'campaign': 'A03-C03', 'week': 13, 'device': 'mobile', 'rule': 'tracking_gap'}` / signals: {"relative_gap": -0.24, "reported": 171.0, "verified": 225.0}
- Evidence: `results/row_findings.json` / `{'campaign': 'A03-C03', 'week': 12, 'device': 'desktop', 'rule': 'tracking_gap'}` / signals: {"relative_gap": -0.24324324324324326, "reported": 84.0, "verified": 111.0}

### 2. Protect advertiser economics before expansion
**Action ID:** A03-BUDGET-DECISION · Tier 0 · COMMERCIAL_GATE · Owner: COO · Review by day 7
**Why:** Quarterly target gap is not a qualified opportunity; conservative economics have priority.
**Proposed action:** Do not seek incremental media; review retain/reallocate/reduce scenarios with CFO after measurement and experiments.
**Success criterion:** Nonnegative conservative hypothetical incremental contribution AND efficiency targets AND strict growth feasibility AND measured test evidence before commercial review
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹45.45L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
- Evidence: `results/account_growth.json` / `A03` / forecast_base_media_inr: 14859777.0
- Evidence: `results/account_growth.json` / `A03` / forecast_media_gap_inr: -1783173.0
- Evidence: `results/account_growth.json` / `A03` / downside_incremental_contribution_inr: -6535603.381489828
- Evidence: `results/account_growth.json` / `A03` / strict_growth_status: "INFEASIBLE"

### 3. Falling conversion volume
**Action ID:** A03-TARGETING-RISK · Tier 1 · REPAIR · Owner: Analytics lead / CRM operations · Review by day 30
**Why:** Lower click-to-booking quality may reflect targeting, serviceability, landing page or demand shift.
**Proposed action:** Investigate serviceable locations and query relevance; exclude only evidenced poor traffic. Confirm the symptom before testing; preserve existing spend controls.
**Success criterion:** Verified booking CVR improves ≥15% and cost per completed booking remains within target.
**Dependencies:** A03-TRACKING-GAP
**Exposed recent campaign media:** ₹19.28L; non-additive scenario value sensitivity ₹9.40L. No incremental media requested.
**Acceptance threshold, not forecast:** cvr: current 3.08%, at least 3.54%.
**Product:** Search · FIX_FIRST · fit: Reach users actively looking for a product or service; separate brand and nonbrand intent.
**Measurement:** Google Ads final conversion with value; match CRM and GA4; segment brand/nonbrand and search terms.
**Risks:** Branded attribution may capture existing demand; broad targeting needs query review and reliable bidding signals.
- Evidence: `results/row_findings.json` / `{'account': 'A03', 'rule': 'targeting_risk', 'weeks': [10, 13]}` / flag_count: 8
- Evidence: `results/row_findings.json` / `{'campaign': 'A03-C02', 'week': 13, 'device': 'desktop', 'rule': 'targeting_risk'}` / signals: {"cvr_ratio": 0.6914276131089414}
- Evidence: `results/row_findings.json` / `{'campaign': 'A03-C02', 'week': 13, 'device': 'mobile', 'rule': 'targeting_risk'}` / signals: {"cvr_ratio": 0.7932297011351012}
- Evidence: `results/row_findings.json` / `{'campaign': 'A03-C02', 'week': 12, 'device': 'desktop', 'rule': 'targeting_risk'}` / signals: {"cvr_ratio": 0.6916896857152219}

### 4. Improve adoption depth: Search
**Action ID:** A03-ADOPTION-M · Tier 2 · PRODUCT_DISCOVERY · Owner: Marketing head · Review by day 45
**Why:** Verified paid-booking conversion quality has weakened; targeting/serviceability needs diagnosis.
**Proposed action:** Audit search queries, serviceable geographies and CRM booking quality before reallocation. Discovery/implementation planning only; do not activate media.
**Success criterion:** Verify product fit, eligibility, conversion setup, proposed test design and approval; improvement not promised
**Dependencies:** A03-BUDGET-DECISION, A03-TRACKING-GAP, A03-TARGETING-RISK
**Exposed recent campaign media:** ₹23.29L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** Search · FIX_FIRST · fit: Reach users actively looking for a product or service; separate brand and nonbrand intent.
**Measurement:** Google Ads final conversion with value; match CRM and GA4; segment brand/nonbrand and search terms.
**Risks:** Branded attribution may capture existing demand; broad targeting needs query review and reliable bidding signals.
- Evidence: `results/product_decisions.json` / `{'account': 'A03', 'product': 'Search'}` / decision_state: "FIX_FIRST"
- Evidence: `results/product_decisions.json` / `{'account': 'A03', 'product': 'Search'}` / product_evidence: {"account_cac": 1593.4631837307154, "account_issue_instances": {"targeting_risk": 8, "tracking_gap": 8}, "account_net_roas": 2.0492400029309787, "account_new_share": 0.6051347337152557, "campaign_ids": ["A03-C01", "A03-C02"], "campaigns_active": true, "period": "weeks 10–13", "product_issue_instances": {"targeting_risk": 8}, "product_metrics": {"cac": 1618.7595552466992, "contribution_after_ads": 993051.3999999999, "cpa": 969.7731057452123, "lost_budget_share": 0.13892429469256817, "net_roas": 2.037590018008968, "new_customers": 1439.0, "outcomes": 2402.0, "spend": 2329395.0, "tracking_gap": 0.0}, "target_cac": 1900.0, "target_cpa": 1450.0, "target_net_roas": 1.55}
- Evidence: `results/account_growth.json` / `A03-M` / pipeline_stage: "BLOCKED"

### 5. Evaluate GA4 / conversion measurement
**Action ID:** A03-ADOPTION-X · Tier 2 · PRODUCT_DISCOVERY · Owner: Measurement and Search specialists · Review by day 60
**Why:** Reported outcomes materially diverge from business ledger.
**Proposed action:** Reconcile final events, value, event IDs, CRM import and conversion windows; validate test events and resolve duplicates. For offline leads confirm Data Manager ingestion. Discovery/implementation planning only; do not activate media.
**Success criterion:** Verify product fit, eligibility, conversion setup, proposed test design and approval; improvement not promised
**Dependencies:** A03-BUDGET-DECISION, A03-TRACKING-GAP, A03-TARGETING-RISK
**Exposed recent campaign media:** ₹0.00L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** GA4 / conversion measurement · FIX_FIRST · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/product_decisions.json` / `{'account': 'A03', 'product': 'GA4 / conversion measurement'}` / decision_state: "FIX_FIRST"
- Evidence: `results/product_decisions.json` / `{'account': 'A03', 'product': 'GA4 / conversion measurement'}` / product_evidence: {"account_cac": 1593.4631837307154, "account_issue_instances": {"targeting_risk": 8, "tracking_gap": 8}, "account_net_roas": 2.0492400029309787, "account_new_share": 0.6051347337152557, "campaign_ids": [], "campaigns_active": false, "period": "weeks 10–13", "product_issue_instances": {}, "product_metrics": null, "target_cac": 1900.0, "target_cpa": 1450.0, "target_net_roas": 1.55}
- Evidence: `results/account_growth.json` / `A03-X` / pipeline_stage: "DISCOVERY"

### 6. Design incrementality holdout
**Action ID:** A03-LIFT-PLAN · Tier 3 · EXPERIMENT_DESIGN · Owner: Measurement and Search specialists · Review by day 60
**Why:** Ad eligibility produces a positive incremental new-customer effect and contribution after incremental media cost; 20% relative MDE for planning.
**Proposed action:** Confirm eligible population, control/treatment split, outcome lag and platform access. Draft preregistration; do not launch.
**Success criterion:** Incremental net revenue × variable margin − incremental media/repair cost; service capacity, consent, refund/churn, contamination; no expansion if conservative bound negative
**Dependencies:** A03-BUDGET-DECISION, A03-TRACKING-GAP
**Exposed recent campaign media:** ₹0.00L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** GA4 / conversion measurement · FIX_FIRST · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/experiments.json` / `A03-L` / planned_independent_n_per_arm: 22898
- Evidence: `results/experiments.json` / `A03-L` / control_rate_proxy: 0.018468871015787907
- Evidence: `results/measurement.json` / `A03` / break_even_incremental_fraction: 0.6899391782093769

Decision at review: agree evidence and responsible owner; do not claim implementation, causal uplift or confirmed budget. Revisit after lag and approved experiments.

## Luma Leaf (fictional) — priority 2
Objective: Acquire profitable first-time buyers; improve repeat purchase
**Commercial stance:** HOLD_INCREMENTAL_MEDIA. Base modeled media target gap ₹-23.80L; downside hypothetical contribution ₹-41.33L. Actual relationship health is unassessed.
**Sponsor:** CMO (illustrative role). Keep client economics and verified outcomes ahead of media quota; consult owner and review at WBR/MBR/QBR.

### 1. Protect advertiser economics before expansion
**Action ID:** A01-BUDGET-DECISION · Tier 0 · COMMERCIAL_GATE · Owner: CFO · Review by day 7
**Why:** Quarterly target gap is not a qualified opportunity; conservative economics have priority.
**Proposed action:** Do not seek incremental media; review retain/reallocate/reduce scenarios with CFO after measurement and experiments.
**Success criterion:** Nonnegative conservative hypothetical incremental contribution AND efficiency targets AND strict growth feasibility AND measured test evidence before commercial review
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹61.03L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
- Evidence: `results/account_growth.json` / `A01` / forecast_base_media_inr: 19734554.0
- Evidence: `results/account_growth.json` / `A01` / forecast_media_gap_inr: -2379630.0
- Evidence: `results/account_growth.json` / `A01` / downside_incremental_contribution_inr: -4132583.0520802042
- Evidence: `results/account_growth.json` / `A01` / strict_growth_status: "INFEASIBLE"

### 2. Rising CPA / weak conversion funnel
**Action ID:** A01-MOBILE-FUNNEL · Tier 1 · REPAIR · Owner: Ecommerce lead · Review by day 30
**Why:** Mobile conversion deterioration is observed; traffic quality, landing experience, intent or checkout may explain it.
**Proposed action:** Localize funnel loss; test the affected stage only after reviewing event quality and matched device traffic. Confirm the symptom before testing; preserve existing spend controls.
**Success criterion:** Mobile conversion rate increases ≥15% relative to pre-test baseline with no desktop or margin deterioration.
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹52.60L; non-additive scenario value sensitivity ₹50.41L. No incremental media requested.
**Acceptance threshold, not forecast:** cvr: current 3.07%, at least 3.54%.
**Product:** GA4 / conversion measurement · DISCOVERY · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/row_findings.json` / `{'account': 'A01', 'rule': 'mobile_funnel', 'weeks': [10, 13]}` / flag_count: 16
- Evidence: `results/row_findings.json` / `{'campaign': 'A01-C01', 'week': 13, 'device': 'mobile', 'rule': 'mobile_funnel'}` / signals: {"desktop_cvr_ratio": 1.166882222813126, "intent_completion_ratio": 0.9456093815440457, "intent_rate_ratio": 0.6436051550749975, "mobile_cvr_ratio": 0.6439533640362807}
- Evidence: `results/row_findings.json` / `{'campaign': 'A01-C02', 'week': 13, 'device': 'mobile', 'rule': 'mobile_funnel'}` / signals: {"desktop_cvr_ratio": 1.119059901409152, "intent_completion_ratio": 0.7396972117383801, "intent_rate_ratio": 0.8179059069506992, "mobile_cvr_ratio": 0.63099876943952}
- Evidence: `results/row_findings.json` / `{'campaign': 'A01-C03', 'week': 13, 'device': 'mobile', 'rule': 'mobile_funnel'}` / signals: {"desktop_cvr_ratio": 0.9975477602498266, "intent_completion_ratio": 0.8218164205066083, "intent_rate_ratio": 0.7585401640251294, "mobile_cvr_ratio": 0.6347709910369717}

### 3. Improve adoption depth: Performance Max
**Action ID:** A01-ADOPTION-M · Tier 2 · PRODUCT_DISCOVERY · Owner: CMO · Review by day 45
**Why:** Mobile conversion deterioration is detected on this product.
**Proposed action:** Audit mobile funnel and test recovery; do not scale through degraded landing/checkout experience. Discovery/implementation planning only; do not activate media.
**Success criterion:** Verify product fit, eligibility, conversion setup, proposed test design and approval; improvement not promised
**Dependencies:** A01-BUDGET-DECISION, A01-MOBILE-FUNNEL
**Exposed recent campaign media:** ₹17.12L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** Performance Max · FIX_FIRST · fit: Goal-based campaign across Google Ads inventory, complementing keyword Search.
**Measurement:** Primary final conversion and trustworthy business value; separate new buyers; test incremental effect.
**Risks:** Overlapping inventory, brand capture, learning shifts, poor assets or incorrect value signals. Audience signals guide learning rather than narrow targeting.
- Evidence: `results/product_decisions.json` / `{'account': 'A01', 'product': 'Performance Max'}` / decision_state: "FIX_FIRST"
- Evidence: `results/product_decisions.json` / `{'account': 'A01', 'product': 'Performance Max'}` / product_evidence: {"account_cac": 1226.2310628892908, "account_issue_instances": {"budget_limited": 8, "mobile_funnel": 16}, "account_net_roas": 3.1455597225736005, "account_new_share": 0.5703644281457713, "campaign_ids": ["A01-C04"], "campaigns_active": true, "period": "weeks 10–13", "product_issue_instances": {"mobile_funnel": 4}, "product_metrics": {"cac": 1172.7390410958903, "contribution_after_ads": 1185597.0, "cpa": 753.9405548216645, "lost_budget_share": null, "net_roas": 2.918001937858859, "new_customers": 1460.0, "outcomes": 2271.0, "spend": 1712199.0, "tracking_gap": 0.0}, "target_cac": 1400.0, "target_cpa": 950.0, "target_net_roas": 2.3}
- Evidence: `results/account_growth.json` / `A01-M` / pipeline_stage: "BLOCKED"

### 4. Investigate lost impression share without raising spend
**Action ID:** A01-BUDGET-LIMITED · Tier 2 · DIAGNOSTIC · Owner: Ecommerce lead · Review by day 45
**Why:** Budget suppresses eligible demand; profitability of the next unit of spend is unproven.
**Proposed action:** Check marginal CPA and net ROAS, then propose a capped budget test only if profitability gates pass. No additional budget now.
**Success criterion:** Lost budget share falls by ≥10 percentage points while CPA and net ROAS stay within targets.
**Dependencies:** A01-BUDGET-DECISION
**Exposed recent campaign media:** ₹14.79L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** Search · FIX_FIRST · fit: Reach users actively looking for a product or service; separate brand and nonbrand intent.
**Measurement:** Google Ads final conversion with value; match CRM and GA4; segment brand/nonbrand and search terms.
**Risks:** Branded attribution may capture existing demand; broad targeting needs query review and reliable bidding signals.
- Evidence: `results/row_findings.json` / `{'account': 'A01', 'rule': 'budget_limited', 'weeks': [10, 13]}` / flag_count: 8
- Evidence: `results/campaign_review.json` / `A01-C02` / recent_lost_budget_share: 0.35200182086268017

### 5. Evaluate GA4 / conversion measurement
**Action ID:** A01-ADOPTION-X · Tier 2 · PRODUCT_DISCOVERY · Owner: Measurement and Search/Shopping specialists · Review by day 60
**Why:** Ledger baseline exists; actual tag configuration, conversion definitions and consent are unverified.
**Proposed action:** Reconcile final events, value, event IDs, CRM import and conversion windows; validate test events and resolve duplicates. For offline leads confirm Data Manager ingestion. Discovery/implementation planning only; do not activate media.
**Success criterion:** Verify product fit, eligibility, conversion setup, proposed test design and approval; improvement not promised
**Dependencies:** A01-BUDGET-DECISION, A01-MOBILE-FUNNEL
**Exposed recent campaign media:** ₹0.00L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** GA4 / conversion measurement · DISCOVERY · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/product_decisions.json` / `{'account': 'A01', 'product': 'GA4 / conversion measurement'}` / decision_state: "DISCOVERY"
- Evidence: `results/product_decisions.json` / `{'account': 'A01', 'product': 'GA4 / conversion measurement'}` / product_evidence: {"account_cac": 1226.2310628892908, "account_issue_instances": {"budget_limited": 8, "mobile_funnel": 16}, "account_net_roas": 3.1455597225736005, "account_new_share": 0.5703644281457713, "campaign_ids": [], "campaigns_active": false, "period": "weeks 10–13", "product_issue_instances": {}, "product_metrics": null, "target_cac": 1400.0, "target_cpa": 950.0, "target_net_roas": 2.3}
- Evidence: `results/account_growth.json` / `A01-X` / pipeline_stage: "DISCOVERY"

### 6. Design incrementality holdout
**Action ID:** A01-LIFT-PLAN · Tier 3 · EXPERIMENT_DESIGN · Owner: Measurement and Search/Shopping specialists · Review by day 60
**Why:** Ad eligibility produces a positive incremental new-customer effect and contribution after incremental media cost; 20% relative MDE for planning.
**Proposed action:** Confirm eligible population, control/treatment split, outcome lag and platform access. Draft preregistration; do not launch.
**Success criterion:** Incremental net revenue × variable margin − incremental media/repair cost; service capacity, consent, refund/churn, contamination; no expansion if conservative bound negative
**Dependencies:** A01-BUDGET-DECISION
**Exposed recent campaign media:** ₹0.00L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** GA4 / conversion measurement · DISCOVERY · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/experiments.json` / `A01-L` / planned_independent_n_per_arm: 23060
- Evidence: `results/experiments.json` / `A01-L` / control_rate_proxy: 0.018341827991464804
- Evidence: `results/measurement.json` / `A01` / break_even_incremental_fraction: 0.48252164635991107

Decision at review: agree evidence and responsible owner; do not claim implementation, causal uplift or confirmed budget. Revisit after lag and approved experiments.

## BrightCourse (fictional) — priority 3
Objective: Increase paid subscribers and diversify acquisition
**Commercial stance:** HOLD_INCREMENTAL_MEDIA. Base modeled media target gap ₹-19.04L; downside hypothetical contribution ₹-68.88L. Actual relationship health is unassessed.
**Sponsor:** CEO (illustrative role). Keep client economics and verified outcomes ahead of media quota; consult owner and review at WBR/MBR/QBR.

### 1. Protect advertiser economics before expansion
**Action ID:** A04-BUDGET-DECISION · Tier 0 · COMMERCIAL_GATE · Owner: Finance lead · Review by day 7
**Why:** Quarterly target gap is not a qualified opportunity; conservative economics have priority.
**Proposed action:** Do not seek incremental media; review retain/reallocate/reduce scenarios with CFO after measurement and experiments.
**Success criterion:** Nonnegative conservative hypothetical incremental contribution AND efficiency targets AND strict growth feasibility AND measured test evidence before commercial review
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹46.49L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
- Evidence: `results/account_growth.json` / `A04` / forecast_base_media_inr: 14939100.0
- Evidence: `results/account_growth.json` / `A04` / forecast_media_gap_inr: -1903538.0
- Evidence: `results/account_growth.json` / `A04` / downside_incremental_contribution_inr: -6887528.4994559875
- Evidence: `results/account_growth.json` / `A04` / strict_growth_status: "INFEASIBLE"

### 2. Declining customer acquisition
**Action ID:** A04-TRIAL-CONVERSION · Tier 1 · REPAIR · Owner: Product / trial activation lead · Review by day 30
**Why:** Intent-to-paid progression has weakened; trial onboarding, fit or pricing may be responsible.
**Proposed action:** Audit trial-to-paid journey; test onboarding with a holdout and retain capture of paid conversions. Confirm the symptom before testing; preserve existing spend controls.
**Success criterion:** Trial-to-paid rate improves ≥15% with no material refund or churn deterioration.
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹46.49L; non-additive scenario value sensitivity ₹19.98L. No incremental media requested.
**Acceptance threshold, not forecast:** intent_completion: current 9.34%, at least 10.74%.
**Product:** GA4 / conversion measurement · DISCOVERY · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/row_findings.json` / `{'account': 'A04', 'rule': 'trial_conversion', 'weeks': [10, 13]}` / flag_count: 46
- Evidence: `results/row_findings.json` / `{'campaign': 'A04-C01', 'week': 13, 'device': 'mobile', 'rule': 'trial_conversion'}` / signals: {"cvr_ratio": 0.862205358509002, "intent_completion_ratio": 0.8187350661004392}
- Evidence: `results/row_findings.json` / `{'campaign': 'A04-C02', 'week': 13, 'device': 'desktop', 'rule': 'trial_conversion'}` / signals: {"cvr_ratio": 0.790346178593237, "intent_completion_ratio": 0.5657850686307332}
- Evidence: `results/row_findings.json` / `{'campaign': 'A04-C02', 'week': 13, 'device': 'mobile', 'rule': 'trial_conversion'}` / signals: {"cvr_ratio": 0.761548175027159, "intent_completion_ratio": 0.6113459921871136}

### 3. Creative fatigue
**Action ID:** A04-CREATIVE-FATIGUE · Tier 1 · REPAIR · Owner: Product / trial activation lead · Review by day 30
**Why:** Higher frequency plus declining CTR and coverage may signal creative wear-out.
**Proposed action:** Refresh distinct creative assets and run an audience-balanced creative test. Confirm the symptom before testing; preserve existing spend controls.
**Success criterion:** CTR improves ≥15% relative; frequency falls or stabilises and downstream CAC is protected.
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹10.71L; non-additive scenario value sensitivity ₹3.43L. No incremental media requested.
**Acceptance threshold, not forecast:** ctr: current 0.66%, at least 0.75%.
**Product:** YouTube · FIX_FIRST · fit: Video campaigns for reach, views and awareness on YouTube and eligible video partners; use goal-appropriate formats.
**Measurement:** Reach/frequency, video engagement, planned lift study if eligible; monitor downstream verified CAC without treating views as sales.
**Risks:** Creative fatigue, view-through attribution, insufficient lift study eligibility; overlapping PMax/Demand Gen video exposure.
- Evidence: `results/row_findings.json` / `{'account': 'A04', 'rule': 'creative_fatigue', 'weeks': [10, 13]}` / flag_count: 8
- Evidence: `results/row_findings.json` / `{'campaign': 'A04-C05', 'week': 13, 'device': 'desktop', 'rule': 'creative_fatigue'}` / signals: {"asset_coverage": 0.49, "ctr_ratio": 0.6889489640595685, "frequency": 4.95}
- Evidence: `results/row_findings.json` / `{'campaign': 'A04-C05', 'week': 13, 'device': 'mobile', 'rule': 'creative_fatigue'}` / signals: {"asset_coverage": 0.49, "ctr_ratio": 0.7667033437468276, "frequency": 4.96}
- Evidence: `results/row_findings.json` / `{'campaign': 'A04-C05', 'week': 12, 'device': 'desktop', 'rule': 'creative_fatigue'}` / signals: {"asset_coverage": 0.49, "ctr_ratio": 0.6583792605201721, "frequency": 5.12}

### 4. Improve adoption depth: Demand Gen
**Action ID:** A04-ADOPTION-M · Tier 2 · PRODUCT_DISCOVERY · Owner: CEO · Review by day 45
**Why:** Trial-to-paid funnel deterioration affects this product.
**Proposed action:** Diagnose trial activation and payment friction before expanding acquisition. Discovery/implementation planning only; do not activate media.
**Success criterion:** Verify product fit, eligibility, conversion setup, proposed test design and approval; improvement not promised
**Dependencies:** A04-BUDGET-DECISION, A04-CREATIVE-FATIGUE, A04-TRIAL-CONVERSION
**Exposed recent campaign media:** ₹9.83L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** Demand Gen · FIX_FIRST · fit: Visual campaigns on eligible YouTube, Discover, Gmail and Google Display Network surfaces; Maps availability may vary.
**Measurement:** Channel controls where available, creative and audience tests, downstream verified customer economics, lift study when eligible.
**Risks:** Inventory overlap with PMax, video and legacy Display; audience eligibility and creative variation; no universal channel availability.
- Evidence: `results/product_decisions.json` / `{'account': 'A04', 'product': 'Demand Gen'}` / decision_state: "FIX_FIRST"
- Evidence: `results/product_decisions.json` / `{'account': 'A04', 'product': 'Demand Gen'}` / product_evidence: {"account_cac": 1534.7966325519974, "account_issue_instances": {"creative_fatigue": 8, "trial_conversion": 46}, "account_net_roas": 1.563725088456428, "account_new_share": 1.0, "campaign_ids": ["A04-C04"], "campaigns_active": true, "period": "weeks 10–13", "product_issue_instances": {"trial_conversion": 8}, "product_metrics": {"cac": 1727.738137082601, "contribution_after_ads": 54773.0, "cpa": 1727.738137082601, "lost_budget_share": null, "net_roas": 1.3890993944560124, "new_customers": 569.0, "outcomes": 569.0, "spend": 983083.0, "tracking_gap": 0.0}, "target_cac": 2400.0, "target_cpa": 2400.0, "target_net_roas": 1.2}
- Evidence: `results/account_growth.json` / `A04-M` / pipeline_stage: "BLOCKED"

### 5. Evaluate GA4 / conversion measurement
**Action ID:** A04-ADOPTION-X · Tier 2 · PRODUCT_DISCOVERY · Owner: YouTube, Demand Gen and measurement specialists · Review by day 60
**Why:** Ledger baseline exists; actual tag configuration, conversion definitions and consent are unverified.
**Proposed action:** Reconcile final events, value, event IDs, CRM import and conversion windows; validate test events and resolve duplicates. For offline leads confirm Data Manager ingestion. Discovery/implementation planning only; do not activate media.
**Success criterion:** Verify product fit, eligibility, conversion setup, proposed test design and approval; improvement not promised
**Dependencies:** A04-BUDGET-DECISION, A04-CREATIVE-FATIGUE, A04-TRIAL-CONVERSION
**Exposed recent campaign media:** ₹0.00L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** GA4 / conversion measurement · DISCOVERY · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/product_decisions.json` / `{'account': 'A04', 'product': 'GA4 / conversion measurement'}` / decision_state: "DISCOVERY"
- Evidence: `results/product_decisions.json` / `{'account': 'A04', 'product': 'GA4 / conversion measurement'}` / product_evidence: {"account_cac": 1534.7966325519974, "account_issue_instances": {"creative_fatigue": 8, "trial_conversion": 46}, "account_net_roas": 1.563725088456428, "account_new_share": 1.0, "campaign_ids": [], "campaigns_active": false, "period": "weeks 10–13", "product_issue_instances": {}, "product_metrics": null, "target_cac": 2400.0, "target_cpa": 2400.0, "target_net_roas": 1.2}
- Evidence: `results/account_growth.json` / `A04-X` / pipeline_stage: "DISCOVERY"

### 6. Design incrementality holdout
**Action ID:** A04-LIFT-PLAN · Tier 3 · EXPERIMENT_DESIGN · Owner: YouTube, Demand Gen and measurement specialists · Review by day 60
**Why:** Ad eligibility produces a positive incremental new-customer effect and contribution after incremental media cost; 20% relative MDE for planning.
**Proposed action:** Confirm eligible population, control/treatment split, outcome lag and platform access. Draft preregistration; do not launch.
**Success criterion:** Incremental net revenue × variable margin − incremental media/repair cost; service capacity, consent, refund/churn, contamination; no expansion if conservative bound negative
**Dependencies:** A04-BUDGET-DECISION
**Exposed recent campaign media:** ₹0.00L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** GA4 / conversion measurement · DISCOVERY · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/experiments.json` / `A04-L` / planned_independent_n_per_arm: 39211
- Evidence: `results/experiments.json` / `A04-L` / control_rate_proxy: 0.010877371906287257
- Evidence: `results/measurement.json` / `A04` / break_even_incremental_fraction: 0.7134437453316573

Decision at review: agree evidence and responsible owner; do not claim implementation, causal uplift or confirmed budget. Revisit after lag and approved experiments.

## ModeLane (fictional) — priority 4
Objective: Grow new buyers and profitable category demand
**Commercial stance:** HOLD_INCREMENTAL_MEDIA. Base modeled media target gap ₹-47.35L; downside hypothetical contribution ₹-108.19L. Actual relationship health is unassessed.
**Sponsor:** CEO (illustrative role). Keep client economics and verified outcomes ahead of media quota; consult owner and review at WBR/MBR/QBR.

### 1. Protect advertiser economics before expansion
**Action ID:** A02-BUDGET-DECISION · Tier 0 · COMMERCIAL_GATE · Owner: CEO / finance lead (validate) · Review by day 7
**Why:** Quarterly target gap is not a qualified opportunity; conservative economics have priority.
**Proposed action:** Do not seek incremental media; review retain/reallocate/reduce scenarios with CFO after measurement and experiments.
**Success criterion:** Nonnegative conservative hypothetical incremental contribution AND efficiency targets AND strict growth feasibility AND measured test evidence before commercial review
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹114.63L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
- Evidence: `results/account_growth.json` / `A02` / forecast_base_media_inr: 37146967.0
- Evidence: `results/account_growth.json` / `A02` / forecast_media_gap_inr: -4735409.0
- Evidence: `results/account_growth.json` / `A02` / downside_incremental_contribution_inr: -10819385.765582763
- Evidence: `results/account_growth.json` / `A02` / strict_growth_status: "INFEASIBLE"

### 2. Poor product-feed quality
**Action ID:** A02-FEED-QUALITY · Tier 1 · REPAIR · Owner: Growth lead / catalog lead · Review by day 30
**Why:** Reduced product eligibility may lower coverage and purchase volume.
**Proposed action:** Fix rejected items and refresh feed; confirm eligible products before raising Shopping budget. Confirm the symptom before testing; preserve existing spend controls.
**Success criterion:** Approval rate ≥95% and conversion rate recovers without breaching CPA target.
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹29.02L; non-additive scenario value sensitivity ₹16.53L. No incremental media requested.
**Acceptance threshold, not forecast:** Mean row feed approval (unweighted; item counts unavailable): current 74.40%, at least 95.00%.
**Product:** Shopping · FIX_FIRST · fit: Product-led ads from Merchant Center catalog; compare Standard Shopping versus feed-backed PMax.
**Measurement:** Item-level eligibility and purchase value; reconcile retailer net revenue, returns and marketplace commission.
**Risks:** Disapprovals, inaccurate price/availability, overlapping PMax inventory, GMV mistaken for net revenue.
- Evidence: `results/row_findings.json` / `{'account': 'A02', 'rule': 'feed_quality', 'weeks': [10, 13]}` / flag_count: 8
- Evidence: `results/row_findings.json` / `{'campaign': 'A02-C03', 'week': 13, 'device': 'desktop', 'rule': 'feed_quality'}` / signals: {"approval": 0.808}
- Evidence: `results/row_findings.json` / `{'campaign': 'A02-C03', 'week': 13, 'device': 'mobile', 'rule': 'feed_quality'}` / signals: {"approval": 0.709}
- Evidence: `results/row_findings.json` / `{'campaign': 'A02-C03', 'week': 12, 'device': 'desktop', 'rule': 'feed_quality'}` / signals: {"approval": 0.728}

### 3. Rising CPA / keyword cost pressure
**Action ID:** A02-BRAND-COST · Tier 1 · REPAIR · Owner: Growth lead / catalog lead · Review by day 30
**Why:** Branded auction cost pressure or saturation; CPC alone cannot establish competitive cause.
**Proposed action:** Review search terms and brand/nonbrand segmentation; test bid limits or reallocation. Confirm the symptom before testing; preserve existing spend controls.
**Success criterion:** CPC ≥10% lower with net revenue and new-customer volume protected.
**Dependencies:** None (actual measurement and commercial gates still apply)
**Exposed recent campaign media:** ₹16.97L; non-additive scenario value sensitivity ₹0.22L. No incremental media requested.
**Acceptance threshold, not forecast:** CPC: current ₹18.66, at most ₹16.79.
**Product:** Search · FIX_FIRST · fit: Reach users actively looking for a product or service; separate brand and nonbrand intent.
**Measurement:** Google Ads final conversion with value; match CRM and GA4; segment brand/nonbrand and search terms.
**Risks:** Branded attribution may capture existing demand; broad targeting needs query review and reliable bidding signals.
- Evidence: `results/row_findings.json` / `{'account': 'A02', 'rule': 'brand_cost', 'weeks': [10, 13]}` / flag_count: 7
- Evidence: `results/row_findings.json` / `{'campaign': 'A02-C01', 'week': 13, 'device': 'desktop', 'rule': 'brand_cost'}` / signals: {"cpc_ratio": 1.2308216509997585}
- Evidence: `results/row_findings.json` / `{'campaign': 'A02-C01', 'week': 13, 'device': 'mobile', 'rule': 'brand_cost'}` / signals: {"cpc_ratio": 1.2400682280150557}
- Evidence: `results/row_findings.json` / `{'campaign': 'A02-C01', 'week': 12, 'device': 'desktop', 'rule': 'brand_cost'}` / signals: {"cpc_ratio": 1.152159233192641}

### 4. Improve adoption depth: Shopping
**Action ID:** A02-ADOPTION-M · Tier 2 · PRODUCT_DISCOVERY · Owner: CEO · Review by day 45
**Why:** Feed degradation is detected in recent Shopping observations.
**Proposed action:** Resolve item disapprovals and verify catalog/feed eligibility; recheck CPA and net ROAS before expansion. Discovery/implementation planning only; do not activate media.
**Success criterion:** Verify product fit, eligibility, conversion setup, proposed test design and approval; improvement not promised
**Dependencies:** A02-BUDGET-DECISION, A02-FEED-QUALITY, A02-BRAND-COST
**Exposed recent campaign media:** ₹29.02L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** Shopping · FIX_FIRST · fit: Product-led ads from Merchant Center catalog; compare Standard Shopping versus feed-backed PMax.
**Measurement:** Item-level eligibility and purchase value; reconcile retailer net revenue, returns and marketplace commission.
**Risks:** Disapprovals, inaccurate price/availability, overlapping PMax inventory, GMV mistaken for net revenue.
- Evidence: `results/product_decisions.json` / `{'account': 'A02', 'product': 'Shopping'}` / decision_state: "FIX_FIRST"
- Evidence: `results/product_decisions.json` / `{'account': 'A02', 'product': 'Shopping'}` / product_evidence: {"account_cac": 641.608082391134, "account_issue_instances": {"brand_cost": 7, "feed_quality": 8}, "account_net_roas": 2.2708251003012307, "account_new_share": 0.5833986415882968, "campaign_ids": ["A02-C03"], "campaigns_active": true, "period": "weeks 10–13", "product_issue_instances": {"feed_quality": 8}, "product_metrics": {"cac": 697.9593554593555, "contribution_after_ads": 701953.0, "cpa": 492.8026829682459, "lost_budget_share": 0.1444788449901863, "net_roas": 1.7248282717948806, "new_customers": 4158.0, "outcomes": 5889.0, "spend": 2902115.0, "tracking_gap": 0.0}, "target_cac": 850.0, "target_cpa": 550.0, "target_net_roas": 1.45}
- Evidence: `results/account_growth.json` / `A02-M` / pipeline_stage: "BLOCKED"

### 5. Evaluate YouTube
**Action ID:** A02-ADOPTION-X · Tier 2 · PRODUCT_DISCOVERY · Owner: Merchant Center and Search specialists · Review by day 60
**Why:** Potential demand-creation use case, but no observed baseline for this product.
**Proposed action:** Establish creative inventory and an objective-specific measurement/holdout plan before considering a test. Discovery/implementation planning only; do not activate media.
**Success criterion:** Verify product fit, eligibility, conversion setup, proposed test design and approval; improvement not promised
**Dependencies:** A02-BUDGET-DECISION, A02-FEED-QUALITY, A02-BRAND-COST
**Exposed recent campaign media:** ₹0.00L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** YouTube · DISCOVERY · fit: Video campaigns for reach, views and awareness on YouTube and eligible video partners; use goal-appropriate formats.
**Measurement:** Reach/frequency, video engagement, planned lift study if eligible; monitor downstream verified CAC without treating views as sales.
**Risks:** Creative fatigue, view-through attribution, insufficient lift study eligibility; overlapping PMax/Demand Gen video exposure.
- Evidence: `results/product_decisions.json` / `{'account': 'A02', 'product': 'YouTube'}` / decision_state: "DISCOVERY"
- Evidence: `results/product_decisions.json` / `{'account': 'A02', 'product': 'YouTube'}` / product_evidence: {"account_cac": 641.608082391134, "account_issue_instances": {"brand_cost": 7, "feed_quality": 8}, "account_net_roas": 2.2708251003012307, "account_new_share": 0.5833986415882968, "campaign_ids": [], "campaigns_active": false, "period": "weeks 10–13", "product_issue_instances": {}, "product_metrics": null, "target_cac": 850.0, "target_cpa": 550.0, "target_net_roas": 1.45}
- Evidence: `results/account_growth.json` / `A02-X` / pipeline_stage: "DISCOVERY"

### 6. Design incrementality holdout
**Action ID:** A02-LIFT-PLAN · Tier 3 · EXPERIMENT_DESIGN · Owner: Merchant Center and Search specialists · Review by day 60
**Why:** Ad eligibility produces a positive incremental new-customer effect and contribution after incremental media cost; 20% relative MDE for planning.
**Proposed action:** Confirm eligible population, control/treatment split, outcome lag and platform access. Draft preregistration; do not launch.
**Success criterion:** Incremental net revenue × variable margin − incremental media/repair cost; service capacity, consent, refund/churn, contamination; no expansion if conservative bound negative
**Dependencies:** A02-BUDGET-DECISION
**Exposed recent campaign media:** ₹0.00L; non-additive scenario value sensitivity ₹0.00L. No incremental media requested.
**Product:** GA4 / conversion measurement · DISCOVERY · fit: Capture meaningful events and key events; create suitable Google Ads conversions, link accounts and reconcile against source-of-truth ledger.
**Measurement:** Event taxonomy, currency/value, deduplication, consent, attribution windows and CRM reconciliation. Enhanced conversions for leads where eligible; check current Data Manager path.
**Risks:** Double-counting primary conversions, different attribution models/window timing, incomplete imports; no causal inference from attribution.
- Evidence: `results/experiments.json` / `A02-L` / planned_independent_n_per_arm: 15344
- Evidence: `results/experiments.json` / `A02-L` / control_rate_proxy: 0.02728754251746137
- Evidence: `results/measurement.json` / `A02` / break_even_incremental_fraction: 0.5813842839869561

Decision at review: agree evidence and responsible owner; do not claim implementation, causal uplift or confirmed budget. Revisit after lag and approved experiments.
