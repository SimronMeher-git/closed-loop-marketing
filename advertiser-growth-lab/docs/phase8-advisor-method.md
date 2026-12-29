# Phase 8 — Intelligent Account Strategy Advisor
Independent AI-assisted portfolio development. The built advisor is **deterministic and rule-based**, not a live generative-AI/LLM integration. All advertisers and source campaign data are synthetic. No actual Google Ads API, execution, user data, customer relationship or spend approval.

## Recommendation architecture
1. Load validated campaign observations and campaign/account registry, re-evaluate Phase 3 findings and trend reviews, Phase 4 product readiness decisions, Phase 5.1 cost-adjusted budget scenarios, Phase 6 account forecast/health/opportunity stages and Phase 7 measurement/experiment proposals.
2. Build 24 account-specific proposed actions. Use recent weeks 10–13 and reference weeks 1–5. Every recommendation has a unique ID, campaign scope, evidence selectors into exact source JSON/CSV, hypothesis, reason, product fit/readiness/risks/measurement, owner, due day, success criterion, dependencies and expected outcome. No causal forecast is attached to a repair. Numbered acceptance targets computed from scoped recent metrics are criteria, not estimated results.
3. Critical (tier 0): measurement discrepancy and commercial hold. Tracking escalation precedes other tier-0 actions. Repair (tier 1): diagnostic fixes; attach general trend alerts to the relevant repair rather than generating duplicate work. Tier 2: budget-limited investigation and product discovery only. Tier 3: experiment design. Tiers dominate scores.
4. Within tier, score = 40% × account-health risk + 30 points × share of the account's recent 4-week spend represented by affected campaigns + 30 points × share of the account's recent net attributed revenue represented by noncausal reference-CVR recovery sensitivity. Shares capped at 1. This is a deliberately simple prioritization heuristic, not trained rankings or experimentally verified ROI. Commercial-gate and product-discovery recommendations do not claim CVR-recovery sizing. No summing overlapping exposures: campaign scope can appear in several recommendations. Product readiness comes from Phase 4, not a claim of platform availability or active use. Dependencies keep repairs and measurement ahead of additional product work.
5. Commercial safeguards: use strict planner feasibility, conservative guardrail and measurement status; all four current account expansion decisions are HOLD_INCREMENTAL_MEDIA. Quota gap is not qualified opportunity. An otherwise feasible model is only a candidate for review with the customer, not approval. No action can request actual incremental spend. No Phase 7 synthetic positive test result is treated as experiment evidence for a real account.
6. Source manifest includes SHA-256 of six input CSVs and six recomputed named output JSON artifacts. Deterministic payload snapshot digest binds the ledger to the advice version; a new snapshot cannot overwrite old action history.

## Current account strategy
| Account | First priority | Scope | Proposed numeric acceptance criterion |
|---|---|---|---|
| HearthLink | Tracking reconciliation | Affected campaign(s); current absolute gap 24.02%, account-wide aggregate gap 6.9% | ≤5% matched cohort gap after lag |
| Luma Leaf | Mobile conversion repair | Recent mobile CVR 3.07% across affected campaigns | ≥3.54% (15% relative target) with economics protected |
| ModeLane | Feed QA | Mean campaign/device/week feed approval 74.4%, unweighted (item counts unavailable) | ≥95% after validating item-level evidence; margin/stock protected |
| BrightCourse | Trial activation | Recent intent-to-outcome progression 9.34% across affected campaigns | ≥10.74% relative target; validate trial-specific cohort and consider churn/refund guardrail |

Additional numeric criteria: ModeLane branded CPC ₹18.66 to ≤₹16.79; HearthLink serviceability CVR 3.08% to ≥3.54%; BrightCourse creative CTR 0.655% to ≥0.753%. These are explicit illustrative acceptance criteria, not predictions, measured client achievements or validated experimental effect sizes. In addition to numerical thresholds, verify business value, attribution, budget constraints and eligibility as applicable.

24 actions: 4 commercial gates, 7 repairs, 8 product discovery, 1 additional budget-limited diagnostic, 4 experiment-design proposals. 5 tier 0, 6 tier 1, 9 tier 2, 4 tier 3. 0 additional media requested. Recommendations not based on actual customer spend.

## Persistent recommendation tracker
SQLite schema in advisor_ledger.sql. Local persistence via advisor_ledger.py supports:
- Initialize against exact snapshot digest; idempotent for same snapshot, fail closed on version conflict. New snapshot requires separate ledger (no auto migration).
- PROPOSED → REVIEWED → PLAN_DRAFTED → SIMULATION_CHECKED; defer, reopen and close-no-action supported. All states refer to simulation/planning. There is no APPROVED/WON/spend-authorized status.
- Explicit simulation acknowledgement, expected revision, actor label and substantive evidence note. Dependencies must be reviewed before plan drafting/checking; review is NOT clearance or approval. Recheck dependencies on later transitions. Ledger payload hash and chained events detect accidental edits/inconsistent state; not a cryptographic trust boundary (a privileged DB editor could rewrite all hashes). SQLite write transaction, version conflict rejection, immutable-in-normal-workflow event log, and spend_authorized=0 schema constraint. No server auth, real reviewer identity or external approval workflow. No actual action outcome is recorded.
- Executed demo persists three synthetic events, closes/reopens database and verifies integrity. The exported demo marks A03-TRACKING-GAP REVIEWED at revision 1 and A03-TARGETING-RISK PLAN_DRAFTED at revision 2. Actual outcomes null. The canonical advisor snapshot retains all recommendations as PROPOSED, separate from demo ledger. The export is results/advisor_ledger_demo.json.

## Run
```sh
python analytics/advisor.py
python analytics/advisor.py --account A03
python analytics/render_advisor.py
python analytics/advisor_ledger.py --db ./my-simulated-ledger.sqlite init
python analytics/advisor_ledger.py --db ./my-simulated-ledger.sqlite transition A03-TRACKING-GAP REVIEWED --expected-revision 0 --actor "Portfolio reviewer" --note "Reviewed synthetic evidence; actual measurement not verified." --simulation
python analytics/advisor_ledger.py --db ./my-simulated-ledger.sqlite list
python analytics/advisor_ledger.py --db ./my-simulated-ledger.sqlite verify
python -m unittest discover -s tests -v
```
Client-ready planning memos generated deterministically in phase8-client-strategy-memos.md with evidence selectors and proposal context. No customer communication sent. Future UI should render these fields and provide safe update controls against the local ledger or explicitly designed authenticated service. No LLM is called.

## Validation and remaining gaps
239/239 tests passed (191 earlier +48 new), including source hashes and reproducibility, priority ordering, evidence counts and linkage, numeric acceptance criteria, rule changes when signal removed, mismatch/authorization rejection, overlapping exposure handling, no fixture claims, no quota-driven expansion; transition rules, persistence, dependency gates, stale edits, snapshot conflicts, rollback, accidental tamper detection, and no spend or actual outcome assertions. See phase8-validation.txt. Existing GitHub application untouched; full UI/browser/security integration testing outstanding. Synthetic data, heuristic rank weights, unsupported actual eligibility/measurement, no measured effects, no real client status, no authenticated identity or migration, no live LLM. Proceed to executive QBR and later interactive application; NO-GO for recruiter publication.
