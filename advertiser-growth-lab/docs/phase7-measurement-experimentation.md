# Phase 7 — Measurement and experimentation centre
Independent AI-assisted portfolio simulation. No live GA4/Google Ads access, campaign execution, real user assignment, client data or causal advertiser result.

## Business measurement and Google implementation plan
Map each primary outcome to verified business records, then align the GA4 event and Google Ads bidding conversion. GA4 recommended events and required parameters should be reviewed with implementation owners. Primary/secondary designation in Ads must avoid counting two actions representing the same business outcome; no changes are executed here.

| Advertiser | Funnel | Primary business outcome | Measurement controls |
|---|---|---|---|
| Luma Leaf | Product view → cart → checkout → purchase | Net fulfilled order; first-time buyer flag | Transaction ID, refunds, currency, checkout error audit |
| ModeLane | View → cart → checkout → completed order | Net commission revenue; new buyer | GMV vs commission distinction; catalog, seller returns and cancellations |
| HearthLink | Lead → qualified → paid booking | Completed paid service booking | CRM booking ID, offline reconciliation, serviceability, lag; enhanced conversions for leads only through approved path |
| BrightCourse | Sign-up → trial → activation → first paid invoice | New paid subscriber | Billing invoice ID, trial cohort, refunds, renewal separation |

GA4 purchase reporting may capture commerce gross order value; an Ads value action for marketplace commission must be deliberately specified, not silently called GMV. Verify primary conversion, source, counting method, currency, transaction IDs, attribution window, time zone and late events. Do not upload PII in GA4 events. Validate consent, permissions and eligibility before enhanced conversions, remarketing or linked account configuration. Project data contains no real personal IDs. Custom events (booking_paid, trial_start, lesson_complete) are explicitly custom.

### QA and discrepancy workflow
1. Compare like cohort, date range, conversion scope, lag and reporting currency.
2. Verify tag and source records with authorized debug/test events; check duplicate or missing transaction/booking IDs and conversion action setup.
3. Reconcile Ads/GA4 attributed conversions with source ledger; investigate modelled conversions, consent gaps, cross-device, attribution window and CRM import delays. Aggregate rate difference alone does not prove tracking error.
4. Validate net business outcome and margin after refunds/cancellations; keep spend expansion blocked until QA and commercial guardrails pass.
5. Escalate to measurement specialist, advertiser analytics and CFO. Re-test after conversion lag.

HearthLink synthetic recent reporting gap −6.9% relative to verified outcome counts (threshold ±5%); requires investigation. No causal diagnosis established.

## Funnel, audiences and attribution
Reconciled Python and independent SQLite funnel for 4 accounts × 2 devices, with recent/reference/full-quarter summaries. 2,392 allocated synthetic geo/intent rows reconcile to the 598 source observations and 16 account/geo/intent summaries. These counts are not unique people, session journeys, actual geographies or observed audience intent. New-customer outcomes and non-new *outcomes* are reported as a composition, not a funnel drop-off or unique returning user counts. Sample sizes derive from aggregate click or intent denominators solely as sensitivity proxies, not actual user conversion rates.

Local SQLite toy six-session fixture verifies sequential stage ordering, duplicate transaction IDs, missing IDs and timestamp ties; only two sessions qualify. The separate public BigQuery draft `ga4_sequential_public_case.sql` (GA4 obfuscated ecommerce sample) implements ordered same-session stages and purchase ID deduplication; it has NOT been executed because no BigQuery access was available. Excluding equal timestamps is conservative, windows can truncate sessions, and no cross-session journey or real cohort data is inferred.

GA4 data-driven attribution distributes credit to touchpoints and may present fractional credits; reporting lookback and channel eligibility change attribution. Google Ads and GA4 can use different conversion/attribution scopes. Neither proves incrementality. A randomized assignment contrast estimates the causal effect of assignment only under design assumptions (no interference, valid randomized units, complete outcomes/lag, consistent measurement); exposure is not guaranteed. Distinguish user-level from geography/cluster-level inference.

## Attribution sensitivity (illustrative)
Holding historical synthetic verified attributed net revenue, media spend and variable margin fixed, the incremental share needed for acquisition-period media break-even is spend / (attributed net revenue × variable margin). No extra remediation costs included here; Phase 5.1 includes those separately. Sweep 0%, 25%, 50%, 75%, 100%; none is a measured causal fraction.

| Account | Minimum incremental share for modeled break-even |
|---|---:|
| Luma Leaf | 48.3% |
| ModeLane | 58.1% |
| HearthLink | 69.0% |
| BrightCourse | 71.3% |

## Proposed experiment roadmap (NOT EXECUTED)
Eight proposals: four repair pilots, four off/on candidate-media eligibility holdouts. Design control/treatment, randomization unit, primary/secondary metrics, hypothesis, guardrails, owner (measurement plan), minimum detectable effect, power, duration, lag and prelaunch gate. Repair tests use a Bonferroni-adjusted two-sided alpha of .0125 for four primaries, 80% planned power, 15% relative lift as MDE; each future standalone lift protocol uses alpha .05 and 20% MDE subject to correcting multiple tests when jointly analyzed. Sample size equal arms via normal approximation; cluster tests need cluster-level variance, historical matched pairs, ICC, and power before launch.

| Account | Repair test | Approx independent units per arm* | Media lift proposal per arm* |
|---|---|---:|---:|
| Luma Leaf | Mobile checkout | 40,330 | 23,060 |
| ModeLane | Compliant feed attributes at product cluster level | 21,635 reference only, not valid cluster N | 15,344 |
| HearthLink | Serviceability targeting after CRM QA | 33,766 if randomized independent units | 22,898 |
| BrightCourse | Trial activation | 10,262 | 39,211 |

*Planning sensitivity using aggregate source rates as proxies; not confirmed unique eligible user counts, feasibility or actual control baselines. Four weeks is assumed enrollment window, with 14–28 days outcome lag; defer if eligible volume, power, capacity, platform support or consent fails. Cluster sensitivity uses example cluster size of 100 and ICC 0.01/0.05/0.10; final power requires cluster-level data. Do not use an individual z-test if intervention or randomization is at category/geo level. For user-based Google Conversion Lift confirm account/campaign availability with Google representative. Geo-based design requires geo-specific power, matched pre-period trends and interference review. Proposed tests are not active concurrently; sequence measurement QA → repair → qualified holdout → executive scale/no-scale decision.

Fixed-horizon protocol: timestamp preregistration before launch, confirm assignment and consent, define inclusion at randomization, capture all assigned outcomes (ITT), do not cherry-pick exposed users, no peeking/early stopping without formal sequential design, reconcile conversion lag, test SRM (p<.01 blocks inference), missing outcomes block interpretation, adjust multiplicity, report effect and uncertainty not p-value alone. Positive primary effect must also reach MDE and have nonnegative lower bound of incremental contribution after incremental media and repair cost. Other listed operational guardrails (refunds/churn, service capacity, creative or feed quality) are proposal requirements; not present in independent synthetic fixture records and would require real data before launch. A passing statistical fixture is NOT a campaign launch approval.

## Executed simulations — not actual proposed experiments
Four independently generated user-level statistical fixtures test the engine; they do not use actual account data or represent executions of the above proposals. Binary conversion probability; zero revenue for nonconverters; simulated order value around advertiser net unit value; fixed per-unit media costs; repair cost charged once. Welch independent-unit difference in mean profit gives confidence interval including all randomized users. Newcombe Wilson confidence interval on difference in proportions; pooled z-test or Fisher exact for sparse counts. All values are hypothetical. In SRM-invalid cases numerical output is diagnostic only and must not be interpreted as an effect.

| Fixture | Control | Treatment | Result |
|---|---:|---:|---|
| A01 positive | 4.765% | 6.550% | PASS_SIMULATED; +1.785 pp, lower adjusted contribution bound ~₹3.07L |
| A02 allocation fault | 5.130% | 7.192% | INVALID_QA; 10,000 vs 13,000 assigned; SRM p≈4.30e−87 |
| A03 negative | 6.440% | 4.400% | NEGATIVE_EFFECT; −2.040 pp |
| A04 costly treatment | 5.140% | 7.190% | GUARDRAIL_NOT_MET; adjusted incremental contribution CI ~−₹12.49L to −₹8.05L despite positive primary |

Additional independent cluster inference fixture: eight hypothetical matched pairs, exact 256 sign assignments, mean paired rate difference +1 percentage point, two-sided p=.0078125. This verifies code arithmetic only, not cluster study feasibility or real balance.

Monte Carlo primary-test check (seed 707, 2,000 repetitions each null and alternative; p0=.05, p1=.06, n=11,591/arm, alpha=.0125): null rejection 29/2000=1.45% (95% Monte Carlo interval 1.01%–2.07%); alternative rejection 1586/2000=79.3% (77.47%–81.02%); agrees with nominal alpha/power within simulation noise. This checks only primary z-test behaviour, not power of the composite profit guardrail.

## Validation
191/191 tests pass (152 prior +39 new). Python/SQL parity, aggregate invariants, attribution sensitivity, exact cluster inference, invalid count and assignment rejection, SRM, sparse outcomes, missing outcomes, lag/sample gate, MDE, profit CI, reproducibility, fixture decisions and Monte Carlo size/power. See phase7-validation.txt. Existing independent GitHub app has not been modified or tested; interactive interface, real data access and later site responsiveness remain pending.

## Verified official documentation (reviewed 29 Dec 2026)
- Recommended events: https://support.google.com/analytics/answer/9267735
- GA4 attribution settings: https://support.google.com/analytics/answer/10597962
- Key events and Ads: https://support.google.com/analytics/answer/10607798
- Google Ads Experiment Center: https://support.google.com/google-ads/answer/16856494
- Conversion Lift user-based eligibility/setup: https://support.google.com/google-ads/answer/12005564
- Lift studies overview (user/geo-based): https://support.google.com/google-ads/answer/16104408
- Offline measurement/enhanced conversions for leads: https://support.google.com/google-ads/answer/15479486
- Public GA4 obfuscated ecommerce sample: https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset (query unexecuted)

## Outstanding defects / limitations
No genuine row-level campaign data, no GA4 access or executed public BigQuery case; no observed conversion lag, user rate or cluster ICC; no empirical attribution calibration; commercial MDE and profit model assumptions unvalidated; no arbitrary sequential peeking implemented; proposed operational guardrails not checked in mock experiment. Individual test inference presumes independent units and valid randomization; cluster fixture uses equal pair weights, no real cluster variance/heterogeneity or interference. No live conversion lift, no client approval, no execution-ready spend. GO to Phase 8 rule-based advisor; NO-GO for publication.
