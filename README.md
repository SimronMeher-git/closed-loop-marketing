# Closed-Loop Marketing & Connected Planning

**[Advertiser Growth & Account Strategy Lab — interactive case study](https://simronmeher-git.github.io/closed-loop-marketing/advertiser-growth-lab/app/)** · [Source and methodology](advertiser-growth-lab/README.md) — independent AI-assisted simulation with synthetic advertiser data.

**[Open the GitHub Pages demo](https://simronmeher-git.github.io/closed-loop-marketing/#performance)** · [Run locally](#run-the-demo)

**[Five-minute walkthrough](docs/interview-guide.md#five-minute-walkthrough)** · [Screenshots](docs/test-evidence.md#screenshot-index) · [Consulting case](docs/consulting-case.md)

Self-directed, AI-assisted portfolio project by **Simron Meher**. Inspired by Deloitte’s documented Closed-Loop Marketing solution and publicly documented Adobe and Anaplan capabilities. The app simulates selected planning and workflow concepts in independent code. Jal & Grove, the product launch, campaign results and creatives are synthetic.

## Credit Risk Analytics Lab

[Explore default risk and review costs](https://simronmeher-git.github.io/closed-loop-marketing/credit-risk-lab/) · [Methods, source and validation](credit-risk-lab/README.md)

This separate AI-assisted study compares logistic regression and gradient boosting on 30,000 historical UCI credit card records. Review costs and intervention effects are illustrative.

## AI Strategy Advisor · V3 extension

[Open the recorded V3 demonstration](https://simronmeher-git.github.io/closed-loop-marketing/advisor/) · [Source, architecture, case study and tests](advisor/README.md)

The advisor is an additive, synthetic portfolio extension. GitHub Pages displays a validated seven-step **recorded** agent execution; it does not run an LLM or a backend. The original five modules, financial model and dataset are unchanged.

## Business problem

Jal & Grove has ₹75 lakh and three months to launch a body wash through Paid Social, Paid Search and Creators. Finance uses a separate budget tracker, handoffs stall in email, creative versions get duplicated and Growth lacks a shared basis for moving spend. The app links campaign intake, monthly funding, work, approved creative and performance so that an allocation decision can be traced from the brief to the forecast.

[![Launch performance with channel metrics and a CPA signal](docs/screenshots/01-performance.png)](docs/screenshots/01-performance.png)

[Budget baseline and revised plan](docs/screenshots/02-planning.png) · [Campaigns and resources](docs/screenshots/03-campaigns.png) · [Asset lineage](docs/screenshots/04-assets.png) · [Published preview](docs/screenshots/05-published.png)

## Project objectives

- Trace the original approved budget, revised allocation and actual spend across campaign and month.
- Turn funded campaigns into scheduled work and trace reviewed creative into a published landing-page snapshot.
- Use campaign performance to justify a controlled reallocation and recalculate the forecast.

## Run the demo

Extract the ZIP and open a terminal in the **parent directory** of the extracted `closed-loop-marketing` folder.

```sh
python -m http.server 8080 --bind 127.0.0.1
```

Use `python3` or Windows `py` if required. Open the [local subpath demo](http://localhost:8080/closed-loop-marketing/#performance). No build, package installation, account or credentials are required. If you run the server from inside the repository, use [http://localhost:8080/](http://localhost:8080/) instead.

### Show the closed loop

1. Open **Performance** and point out Discovery Reels' January CPA of ₹867 against its ₹480 target.
2. Propose a **200000** transfer from March Discovery Reels to March High-Intent Search, then approve it in the register. A full removal is blocked when the source month has campaign tasks.
3. In **Budget & scenarios**, compare original and revised March allocations. Discovery stays at ₹9 lakh in the original column and falls to ₹7 lakh in the revised column. High-Intent Search stays at ₹10 lakh originally and rises to ₹12 lakh after approval. The fresh demo portfolio remains ₹67 lakh allocated. Base forecast attributed revenue increases by **₹2,20,550** under the stated assumptions.
4. Show campaign work and the creative-to-landing-page trail. Change the forecast scenario and show that existing actuals stay fixed. Use **Reset demo** to repeat the sequence.

## Solution architecture

```mermaid
flowchart TD
  P["Budget and scenarios"] -->|"Funded campaign-month"| W["Campaigns and resources"]
  W -->|"Campaign ID"| D["Versioned creative"]
  D -->|"Approved asset version and campaign ID"| C["Landing-page snapshot"]
  P -->|"Original and revised plans"| M["Actuals and performance"]
  M -->|"Transfer request and decision"| P
```

Native HTML, CSS and JavaScript render five views on one validated browser model. State persists in local storage. Campaign IDs connect funding, work, actuals and creative versions. The CMS pins both asset version and campaign ID in the published snapshot. Actuals are manual synthetic inputs keyed by budget line. Proposed production integrations and role boundaries are documented in the [consulting case](docs/consulting-case.md).

**Original approved** is the first approved amount for each campaign-month line. New approvals add new original lines. **Revised allocation** reflects approved transfers. **Actual spend** is the recorded monthly snapshot. Forecasts and current targets use the revised plan. Both original-to-actual and revised-to-actual spend variances are visible by channel. See the [forecast assumptions](docs/consulting-case.md#forecast-assumptions-and-decision-limits).

## Tests and GitHub Pages

Run `npm test` from the repository root for the domain suite. The [test evidence](docs/test-evidence.md) includes browser commands, observed results and the verified repository-subpath URL. The app uses relative resource URLs, standard `.js` modules, hash navigation and a `.nojekyll` file.

GitHub Pages uses **Deploy from a branch → main → /(root)**. Run the browser suite with the project URL to verify a deployment. [GitHub Pages publishing documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## Consulting deliverables and sources

The [consulting case](docs/consulting-case.md) includes the current and future process maps, operating model, RACI, data model, integration touchpoints, business case, implementation roadmap and change plan. The [requirements and UAT matrix](docs/requirements-and-uat.md) covers the manifesto, stories, sprint plan and acceptance criteria. The [interview guide](docs/interview-guide.md) includes a five-minute demo.

Primary references include [Deloitte’s Closed-Loop Marketing solution](https://www.deloitte.com/us/en/alliances/anaplan-adobe-alliances-closed-loop-marketing.html), [Adobe Workfront Planning](https://experienceleague.adobe.com/en/docs/workfront/using/adobe-workfront-planning/adobe-workfront-planning-architecture/connect-record-types-overview), [AEM Assets](https://experienceleague.adobe.com/en/docs/experience-manager-cloud-service/content/assets/manage/manage-metadata), [AEM Sites](https://experienceleague.adobe.com/en/docs/experience-manager-cloud-service/content/sites/authoring/sites-console/publishing-pages) and [The Anaplan Way](https://community.anaplan.com/kb/articles/23242-discover-the-anaplan-way-project-methodology). The [source register](docs/sources.md) maps these references to simulated capabilities.

## Scope and limitations

Approvals are simulated in a single browser. The app has no shared state, authentication, concurrent editing, enforced role separation or production audit log. Browser storage can be cleared or edited. Creative versions use bundled files and pre-made renditions. Publication is a local snapshot. Live vendor platforms, Edge Delivery Services, file uploads, ad APIs, period-close locks and automated attribution are outside the MVP.

Forecasts assume constant scenario CPA and order value within each campaign, full use of unspent budget and independent channel response. Cross-channel effects and saturation can change marginal results. Attributed revenue is synthetic and cannot establish incremental impact. The single approved baseline per line preserves its first commitment and does not provide period-by-period historical plan snapshots.

[Requirements and UAT](docs/requirements-and-uat.md) · [Source register](docs/sources.md) · [Interview one-pager](docs/Simron_Meher_Project_One_Pager.pdf)
