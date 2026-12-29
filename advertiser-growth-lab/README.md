# Advertiser Growth & Account Strategy Lab
**Simron Meher | Independent AI-assisted portfolio simulation | December 2026**

[Interactive dashboard](https://simronmeher-git.github.io/closed-loop-marketing/advertiser-growth-lab/app/) · [Case study](docs/phase11-recruiter-summary.md) · [Executive QBR briefs](docs/phase9-executive-qbr.md) · [Validation](docs/phase11-final-review.md)

A customer-first advertising and account growth simulation for commerce and digital platforms. Four fictional advertisers confront different growth problems: mobile checkout, marketplace feed quality, conversion reconciliation and trial activation. **All advertiser data and business outcomes are synthetic.** No real client relationship, Google Ads campaign execution, API integration, live AI model or causal lift is claimed. The advisor is a transparent rule-based analytical engine.

## What to explore
- **Diagnose:** 598 campaign-week-device records across 23 campaigns; Python and SQLite performance metrics, troubleshooting and evidence-based product decisions.
- **Recommend:** 44 product decisions across four accounts; 24 prioritised recommendations; campaign blueprint, measurement goals and eligibility risks.
- **Optimise:** 36 constrained budget/readiness scenarios, three uncertainty responses, diminishing returns and advertiser profitability. The browser explores precomputed SciPy/HiGHS results, not arbitrary new solver runs.
- **Manage:** quarterly revenue forecast, account health, pipeline, 90-day plans, proposed experiments and downloadable QBRs.
- **Decide:** all strict simulated optimisation cases are infeasible. Repair and validate before considering incremental spend. No simulated plan authorises spend.

## Reproduce
Python 3.10+ and Node 20+ recommended. From this directory:
```sh
python -m pip install -r requirements.txt
python analytics/build_app.py --output app/data.json
python -m unittest discover -s tests -v
node --test app/model.test.mjs
python analytics/final_audit.py
python -m http.server 8000 --directory app
```
Open http://localhost:8000. The supplied snapshot supports static hosting. Browser notes are local, not a shared database. SQLite action-ledger simulation is available separately.

## Evidence and methods
| Area | Documentation |
|---|---|
| Dataset and assumptions | [Data dictionary](docs/data-assumptions.md) |
| Campaign diagnosis | [Methods](docs/phase3-method.md), [Troubleshooting playbook](results/troubleshooting_playbook.json) |
| Google advertising product strategy | [Product framework and official sources](docs/phase4-product-strategy.md) |
| Budget optimisation | [Optimisation methods](docs/phase5-optimisation.md), [Remediation](docs/remediation-report.md) |
| Account strategy | [Planning and discovery](docs/phase6-account-planning.md), [Joint business plans](docs/phase6-joint-business-plans.md) |
| Measurement and experimentation | [Measurement methods](docs/phase7-measurement-experimentation.md) |
| Recommendation engine | [Advisor methods](docs/phase8-advisor-method.md), [Client strategy memos](docs/phase8-client-strategy-memos.md) |
| Executive account management | [Four QBR briefs](docs/phase9-executive-qbr.md), [QBR data](results/qbr.json) |
| Validation | [Final audit](docs/phase11-final-review.md), [Python output](docs/phase11-python-validation.txt), [JS output](docs/phase11-js-validation.txt) |

The original native presentation is private; its source layout and frozen data are included, but local Node alone cannot render that native deck. QBRs can be downloaded and printed from the public dashboard.

## Validation and limitations
268 Python tests and 52 JavaScript tests passed in the final audit, plus 111 overlapping arithmetic checks; a fresh snapshot matched byte-for-byte. The strict self-assessment scored 87/100, below the 90 target. Not an independent Google review. Synthetic validation is not empirical campaign validation. No real-data experiment, live campaign implementation or live model integration. This public project is a practice case, not professional achievements. Original portfolio modules are separate.
