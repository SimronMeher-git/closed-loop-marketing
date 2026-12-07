# Closed-loop marketing for Jal & Grove

**Simron Meher · Self-directed, AI-assisted portfolio project**

**Case decision.** Pilot one shared digital launch workflow before extending it to brands, markets or production platforms.

## Executive summary

Jal & Grove is a fictional Indian FMCG company launching a 250 mL Moss & Lime body wash. Its three-month ₹75 lakh ceiling must cover Paid Social for discovery, Creators for trial-building content and Paid Search for high-intent capture. The working hypothesis is that digitally active urban shoppers respond to a fresh everyday personal-care proposition. Validate the audience and messaging during the pilot through creative and landing-page tests. No market research or employer data is represented here.

Separate spreadsheets, email reviews and inconsistent asset naming make it hard to know what Finance funded, whether a creative is ready or where spend should move. The pilot connects these decisions with common identifiers, visible approvals and a recurring Marketing–Finance review. Start with a ₹67 lakh approved plan and ₹8 lakh unallocated. Use the reserve for evidence-backed briefs and shift existing allocations when a channel underperforms, subject to approval and remaining funds.

## Current and future process

```mermaid
flowchart TD
  A["Brand briefs in email"] --> B["Finance tracks its own budget"]
  B --> C["Teams produce and approve creative in threads"]
  C --> D["Web publishes from shared folders"]
  D --> E["Growth compiles results after launch"]
  E -. "Manual reconciliation" .-> B
```

```mermaid
flowchart TD
  A["Brand submits brief and target"] --> B{"Finance approves allocation"}
  B -- "Return" --> A
  B -- "Fund" --> C["Ops assigns work and capacity"]
  C --> D{"Creative and page approvals"}
  D -- "Rework" --> C
  D -- "Approve" --> E["Publish pinned asset version"]
  E --> F["Growth reconciles spend and funnel"]
  F --> G{"Marketing and Finance review transfer"}
  G -- "Approve" --> B
  G -- "Hold" --> F
```

The prototype records a budget request, reviews a creative and runs analytics on one application state. The operational forum below defines who is accountable when the prototype becomes a shared business process.

## Operating model

| Dimension | Future state | Control and evidence |
|---|---|---|
| People | Brand owns launch outcomes, Finance authorizes spend, Marketing Ops owns intake and capacity, Creative owns the assets, Web owns publishing and Growth owns measurement. | Role owner and deputy documented. Brand and Finance attend the weekly review. |
| Process | One brief enters planning. Finance approves a monthly allocation. Ops commits capacity. A reviewer approves the asset, then Web obtains page approval and publishes. Growth logs actuals weekly and reconciles at close. | Budget request, task predecessor, approved asset version, published snapshot and transfer rationale. |
| Technology | Planning manages the financial envelope. Work management tracks demand and capacity. DAM holds creative and revision notes. CMS references DAM. Reporting reconciles cost and results. | Prototype uses one data model. Production handoffs use governed IDs and versioned interfaces. |
| Data | Campaign ID is the integration key. Each month has one approved line per campaign. Creative metadata has title, owner, folder, tags and version. Orders and spend are reconciled before reporting. | Monitor campaign ID completeness, close variances, missing required tags and version mismatches. |

| Decision or activity | Brand | Finance | Ops | Creative | Web | Growth |
|---|---|---|---|---|---|---|
| Approve audience, brief and KPI targets | A/R | C | C | C | I | C |
| Approve allocation and transfers | C | A/R | C | I | I | C |
| Schedule campaign and resolve capacity | C | I | A/R | R | C | C |
| Produce and approve creative | A | I | C | R | C | C |
| Approve landing page and release | A | I | C | C | R | C |
| Reconcile actuals and recommend transfer | C | C | C | I | I | A/R |
| Train users and run adoption reviews | C | C | A/R | C | C | C |

A = accountable, R = responsible, C = consulted, I = informed. Finance owns the funding decision. Brand owns the release decision. In production the approver and requester should be distinct authorized users.

## Functional architecture and data model

```mermaid
flowchart TD
  P["Planning and approval"] -->|Campaign and funded month| W["Work management"]
  W -->|Campaign ID| D["Digital assets"]
  D -->|Approved version and campaign ID| C["Content release"]
  C -->|Campaign tracking URL| R["Performance reporting"]
  R -->|CPA evidence and transfer request| P
```

The diagram depicts the proposed process and data handoffs. In the MVP, modules use a shared in-browser model. Creative versions carry a campaign ID, and the page draft and published snapshot pin that ID and the selected asset version. The app links at campaign level. Production brief creation, tracking URLs and asset links to individual tasks remain proposed handoffs.

```mermaid
erDiagram
  CAMPAIGN ||--o{ BUDGET_LINE : funds
  CAMPAIGN ||--o{ TASK : schedules
  OWNER ||--o{ TASK : owns
  BUDGET_LINE ||--o| ACTUALS : measures
  BUDGET_LINE ||--o{ TRANSFER : supplies
  BUDGET_LINE ||--o{ TRANSFER : receives
  CAMPAIGN ||--o{ ASSET_VERSION : links
  ASSET ||--|{ ASSET_VERSION : contains
  ASSET_VERSION ||--o{ CONTENT_REVISION : referenced_by
```

| Entity | Grain and keys | System of record in a production design |
|---|---|---|
| Campaign | Campaign ID, one channel, objective, baseline CPA and order value | Work management for brief, approved commercial assumptions in planning |
| Budget line | Campaign ID × month; unique approved record; first approved amount and current amount, both in whole INR | Financial planning; only Finance changes approved commitments |
| Forecast | Campaign ID × month × scenario; channel rolls up from campaign | Planning; Base, Optimistic and Pessimistic calculated on demand |
| Actuals | One cumulative spend and funnel snapshot per budget line | Finance owns reconciled cost; measurement layer owns attributed orders and revenue |
| Task | Task ID, campaign, owner, due date, planned hours and optional predecessor | Work management |
| Asset and version | Asset ID plus version and campaign ID; tag, folder, owner and feedback | DAM |
| Content | One draft and one published snapshot in MVP, each pins a campaign ID and an asset ID plus version | CMS with approval and revision history in production |
| Transfer | Transfer ID, source and destination line IDs, amount, rationale and decision | Planning approval register |

## Integration touchpoints

| Handoff | Contract and control |
|---|---|
| Planning → work management | Pass campaign ID, month, approved limit and version. Update existing work by ID. Reject missing campaigns and out-of-order updates. |
| Work management → DAM → CMS | Pass creative brief ID and campaign ID, then return asset ID, approved version and rendition URI. Gate CMS publishing on approved reference. |
| Ad platforms and order events → measurement | Use campaign ID mapped to UTM and platform IDs, one attribution window and de-duplicated order IDs. Reconcile refunds and time zones in the warehouse. |
| Finance → measurement → planning | Load reconciled cost by campaign × month. Match Control totals in INR. Quarantine unmatched lines and rerun by external ID and period. Analysts propose transfers and Finance approves them. |

Production adds a shared database, authentication and role separation, immutable decision logs, idempotent ingestion, reconciliation, retries and exception routing. The portfolio demonstrates the approval rules in one browser.

## Illustrative business case

- January Discovery Reels CPA was ₹867 against ₹480 target, while High-Intent Search was about ₹278 against ₹320 target. These are attributed results. They may reflect different funnel roles, so a production decision would also examine marginal CPA, reach impact and test evidence.
- Transfer ₹2 lakh from March Discovery Reels to March High-Intent Search. Under Base assumptions this removes 417 forecast orders at ₹850 and adds 625 at ₹920. Forecast attributed revenue rises by ₹2,20,550 and modeled contribution by about ₹1,21,303 at a 55% contribution margin before advertising. Total approved spend stays constant. These are synthetic forecasts with fixed efficiencies and no diminishing returns.
- Under that same transfer, search needs about 386 additional orders at ₹920 to replace ₹3,54,450 of lost social revenue, equivalent to roughly ₹518 search CPA at the margin. Finance should cap the test, inspect marginal results weekly and stop if the threshold is missed or discovery reach deteriorates.
- Example workflow value. At 20 briefs per quarter, a measured saving of one hour per brief at a loaded ₹1,000/hour would be ₹20,000 per quarter. Both assumptions require time-study validation. Net business value must then subtract licensing, integration, maintenance and adoption costs. No savings or revenue have been realized.

### Forecast assumptions and decision limits

| Assumption or constraint | Effect on the decision |
|---|---|
| Constant CPA and order value within each campaign and scenario | Spend changes forecast orders at the same unit economics throughout the range. Base uses ₹480 CPA and ₹850 order value for Discovery, and ₹320/₹920 for High-Intent Search. The selected scenario multiplies campaign CPA and order value for remaining funds only. Actuals stay fixed, and the model assumes all remaining funds are spent. |
| Channel interdependencies | Social and Creators can create awareness that later converts through Search. Cutting discovery may lower branded search volume, retargeting audiences or conversion rates. The forecast uses independent campaign inputs and excludes those feedback effects. |
| Attribution | The dataset uses manually entered, synthetic attributed orders and revenue. It has no identity stitching, cross-channel deduplication, attribution window rule, or experimental holdout. Attribution can favor the final touch and can double-count orders in overlapping source exports. Observed ROAS and the modeled increase do not establish incremental revenue. |
| Diminishing marginal returns | The next ₹2 lakh in Search may cost more per order as high-intent inventory saturates or competition rises. The Base forecast uses planning average CPA as a marginal proxy. Run a capped test, check reach and marginal CPA against the illustrative ₹518 threshold, and use a holdout or geo experiment where feasible before scaling. |

Forecast conversions add recorded conversions to floor(unspent budget ÷ scenario CPA). Forecast revenue adds recorded revenue to forecast incremental orders × scenario order value, rounded to whole rupees. Optimistic multiplies CPA by 0.85 and order value by 1.08. Pessimistic uses 1.20 and 0.92.

Each budget line retains its first approved amount. The current allocation and actual spend are separate. Approvals prevent a transfer from reducing a campaign-month with tasks to zero, including completed tasks that remain in the historical work record. This is a positive-funding check. Task costs and minimum viable campaign spend are outside the model.

## Roadmap and change plan

| Phase | Timing (illustrative) | Deliverables and exit criteria |
|---|---|---|
| Discover and design | Weeks 1–2 | Interview Brand, Finance, Creative, Web and Growth. Baseline approval time and reconciliation gaps. Agree manifesto, ownership, vocabulary, and test dataset. |
| Build planning and work | Weeks 3–4 | Establish campaign hierarchy and fee treatment. Reconcile approved budgets to the ledger, trial a real approval with synthetic data and sign off capacity rules. |
| Build assets and measurement | Weeks 5–6 | Pilot metadata and version gates, ingest test spend and orders, reconcile the funnel, and demonstrate the transfer decision. |
| UAT and controlled launch | Weeks 7–8 | Run role-based UAT, agree rollback and freeze scope, resolve blocking defects, train users, and obtain sponsor/Finance go-live approval. |
| Hypercare and improve | Weeks 9–10 | Daily exception triage, twice-weekly office hours, weekly KPI review and clear hand-off to Ops and Finance owners. |

| Cornerstone | Application throughout delivery |
|---|---|
| Process | Map handoffs and exception paths with approvers. Run a weekly decision forum with time-boxed actions and a named owner for each decision. |
| Data | Inventory sources, define grain and metric glossary, reconcile control totals, validate identifiers, and assign data stewards before integrations. |
| Model | Prototype one launch and three scenarios. Peer-review calculations, reconcile rollups, test adverse cases and freeze before UAT. |
| Deployment | Plan adoption from discovery. Name champions, run role-based practice, rehearse cutover and rollback, and schedule hypercare. |

The sponsor explains the change at kickoff. Ops runs role-based training with one finance approval, one asset handoff and one transfer exercise per user group. Creative and Growth champions bring real exceptions to office hours. Pilot KPIs include ≥90% of briefs using standard intake, ≥95% of new assets with required metadata, ≥95% of monthly spend matched to campaigns, and 20% shorter median brief-to-ready time versus measured baseline. These are proposed success criteria. Ops reviews weekly adoption by role and follows up where the old email workflow persists.
