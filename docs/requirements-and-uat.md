# Manifesto, backlog and acceptance

**Manifesto.** Give Brand and Finance a shared, defensible view of the Moss & Lime launch so every funded campaign, approved creative and reallocation can be traced to a decision. Pilot one brand, one quarter, three digital channels and five modules. Success requires a traceable browser workflow, reconciled math and repeatable acceptance tests. Simron is the portfolio presenter. Brand sponsors the fictional pilot and Marketing Ops owns functional acceptance.

| Priority | User story | Acceptance criteria | Sprint |
|---|---|---|---|
| P0 | As Brand, I create a brief and submit monthly funding. | New campaign is Draft. One approved line per campaign/month. | 1 |
| P0 | As Finance, I approve or reject allocations. | Approved status funds execution. Reject or block over-ceiling cases. | 1 |
| P0 | As Marketing Ops, I allocate hours to funded work. | Due date falls in a funded month, owner has capacity and predecessor gates completion. | 1 |
| P0 | As Finance, I assess scenarios. | Remaining-budget forecast changes while actuals and targets stay fixed. | 1 |
| P0 | As Creative, I search, version and review artwork. | Folders, metadata, tags and status narrow results. Review decisions require feedback and versions are retained. | 2 |
| P0 | As Web, I publish an approved landing page. | Requires page and current asset version approval. Published snapshot survives edits. | 2 |
| P0 | As Growth, I capture actuals and report variance. | Actuals are cumulative by budget line. Funnel and spend checks reconcile with role-ready reports. | 2 |
| P0 | As Finance, I approve a performance-led transfer. | Revised same-month allocations update once, original approvals stay fixed and the forecast refreshes. The source month retains funding when it has tasks. | 2 |
| P1 | As a reviewer, I inspect usage and renditions. | DAM shows campaign, version, local published usage and bundled web/square images. | 2 |
| P1 | As a presenter, I repeat the sequence on a clean dataset. | Form actions persist on reload. Reset restores training data. | 2 |
| P2 | As Ops, I automate the production handoffs. | Requires shared state, permissions, APIs, lineage and audit evidence. | Future |

**Sprint 1.** Scope, research, definitions, seed data, domain rules, planning and work management. Exit with reconciled ceiling and capacity tests.

**Sprint 2.** Creative and CMS controls, reporting, transfers, browser UAT and portfolio packaging. Exit with a full loop, screenshots and a known-limitations review.

For a client rollout, a Product Owner ranks the backlog, Ops reviews scope in daily standups, the sponsor reviews each increment, and a Finance–Brand–Web trio signs off UAT.

| ID | Acceptance scenario and expected outcome | Evidence |
|---|---|---|
| U01 | Create Search Retargeting, fund ₹3 lakh in March and approve. Portfolio reaches ₹70 lakh. Optimistic recalculates forecast. | Browser |
| U02 | Request ₹8,00,001 before the new approval. Block it. Competing requests cannot breach ceiling at approval. | Browser and domain |
| U03 | Assign two March tasks to Meera and block completion until the predecessor is done. Calendar and utilized hours update. | Browser |
| U04 | Request 47 more March hours with 18 of 64 already used. Reject. | Browser and domain |
| U05 | Find creative, reject v1, register and review v2, approve and open rendition. | Browser |
| U06 | Attempt page approval with creative in Review. Block publication and recheck asset version at publish. | Browser and domain |
| U07 | Publish approved page. New content draft leaves the previously published approved asset snapshot intact. | Browser and domain |
| U08 | Record ₹1 lakh media spend, 150,000 impressions, 5,000 clicks, 400 conversions and ₹3.6 lakh revenue. Verify 400 / 857 conversions, 3.60× ROAS and ₹20.4 lakh portfolio spend. | Browser and domain |
| U09 | Enter spend above the line limit, an invalid funnel or negative revenue. Reject. | Browser and domain |
| U10 | Move ₹2 lakh from March Social to March Search. Search increases to ₹12 lakh in March and ₹29 lakh for the campaign. Total allocation stays ₹70 lakh, forecast increases ₹2,20,550 and values persist. | Browser and domain |
| U11 | Propose an over-limit transfer or approve after intervening spend. Reject and preserve prior allocations. | Browser and domain |
| U12 | Open mobile views and reset. Seeded actual spend ₹19.4 lakh returns, with no new campaign. | Browser |
| U13 | Block zeroing a task-bearing month at proposal, and block approval if a task is added after proposal. Allow zeroing a task-free, unspent month. | Browser and domain |
| U14 | Preserve original approval through repeated transfers, show original, revised and actual separately, and reconstruct old baselines from approved transfers. | Browser and domain |
| U15 | Trace campaign ID through the creative version and pinned publication. A later reassignment leaves the old snapshot intact. | Browser and domain |
| U16 | Serve the repository from /closed-loop-marketing/. Load modules and resources within the URL prefix and complete the full workflow. | Browser |

These are portfolio acceptance checks against synthetic fixtures. The execution record is in [domain-results.txt](domain-results.txt) and [browser-results.txt](browser-results.txt). The operating roles in the proposed client UAT have not independently signed off this portfolio.
