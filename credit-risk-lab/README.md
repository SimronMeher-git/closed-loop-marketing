# Credit Risk Analytics Lab

AI-assisted educational case study • Historical next-month default • No lending decisions

[Open interactive results](https://simronmeher-git.github.io/closed-loop-marketing/credit-risk-lab/) · [Execution log](results/log.txt) · [Checks](checks.txt)

## The decision

Who might warrant a closer look if missing a default costs four times as much as unnecessarily flagging a customer? On a 6,000-client holdout the selected model flagged 2,191 clients. It caught 930 defaults and missed 397. Of those flagged, 1,261 did not default. A review team would need capacity for 36.5% of the population. These flags alone cannot justify adverse action.

## Reproduce

Use Python 3.12 (tested on 3.12.16) in a fresh virtual environment. From this folder run

    python -m pip install -r requirements.txt
    python run.py > results/log.txt
    python verify.py
    python view.py

The first run downloads the original UCI ZIP unless uci.zip is present. The script checks the original SHA-256 before reading the second header row with xlrd. A changed archive requires a new provenance review. Run with assertions enabled. Two executions produced byte-identical results in the tested environment. The second reran the same specification without tuning. Results include ID-free predictions for private audit. The viewer embeds aggregates only.

Exclude uci.zip, private prediction CSVs and local environments from Git. Generate the prediction files locally before verification. No dependencies on the marketing app or its synthetic data.

## Source and preparation

Yeh, I. (2009). [Default of Credit Card Clients](https://doi.org/10.24432/C55S3H). UCI Machine Learning Repository, [record 350](https://archive.ics.uci.edu/dataset/350/default), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived summaries, transformations and predictions here are our own. Taiwan, April–September 2005. The workbook's next-month default indicator is 1 for default and 0 otherwise. No fraud label, recovery amounts or intervention outcomes.

30,000 unique IDs, no missing values, 23 candidate features. ID indexes the split only. Excluded sex, age, education and marriage from prediction. Training code counts are saved, including undocumented education and marriage categories. The 19 retained inputs are credit limit in NT dollars, six statement amounts, six previous payment amounts (suffixes 1–6 run September to April) and six repayment statuses (PAY_0 then PAY_2 through PAY_6 in the same order). Preserve negative statement balances. UCI defines −1 as timely and 1–8 as months late, 9 as nine or more. Treat undocumented −2 and 0 as distinct nominal codes without assigning meanings. Vocabularies come from training only. Logistic uses one-hot codes and standardized monetary variables, boosting uses native categorical splits and raw monetary values. Unseen codes map to ignored indicators or unknown tree categories.

## Statistical findings

Stratified seed 41 splits yielded 18,000 training (3,982 defaults), 6,000 validation and 6,000 test (1,327 each). Overall default prevalence was 22.12%. Always predicting no default gives 77.88% accuracy and zero recall. Retain natural prevalence without class weighting to support probability estimation.

Training limits had median NT$140,000, IQR 50,000–240,000 and mean 167,999. September and August statements were strongly correlated (Spearman ρ 0.910). Credit limit and September payment had weak negative associations with default (−0.171 and −0.155). September statement size alone had little monotonic association (−0.020). Correlated histories can spread importance across months. See summary.csv and spearman.csv in results/.

Exploratory Pearson independence test at 5% on training clients only. Under the null, next-month default rates are equal for September status ≥2 and remaining codes. Observed 1,302/1,853 (70.26%) versus 2,680/16,147 (16.60%), a 53.67 percentage point gap. χ²(1) = 2,778.86, p < 0.001 (floating-point underflow in log). Reject independence. Minimum expected count 409.9. Assumes independent client records, which unique IDs alone cannot establish. Shared households or selection effects may affect inference. This association does not establish causality.

## Model comparison

Fixed L2 logistic baseline versus 120 rounds of histogram gradient boosting with up to 15 leaves. Logistic makes additive log-odds effects easy to inspect. Trees allow nonlinear payment effects and interactions. No validation refit. Choose highest validation average precision (AP) for minority-class ranking. Lock all cutoffs before scoring test. PR is trapezoidal area, distinct from stepwise AP. Matrices show TN / FP / FN / TP.

|Split and model|ROC-AUC|AP|PR|Brier|Cutoff|Precision|Recall|Matrix|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|Validation logistic|.7715|.5375|.5367|.1363|.21|.4792|.5983|3810 / 863 / 533 / 794|
|Validation boosting|.7834|.5602|.5601|.1341|.19|.4192|.6880|3408 / 1265 / 414 / 913|
|Test logistic|.7695|.5316|.5311|.1373|.21|.4808|.5848|3835 / 838 / 551 / 776|
|Test boosting|.7820|.5526|.5524|.1343|.19|.4245|.7008|3412 / 1261 / 397 / 930|

Boosting captured 154 more defaults at the expense of 423 more false alerts at the respective cutoffs. Raw probability reliability is assessed in ten equal-width bins, omitting empty bins (split/model CSVs). Lower Brier is better. In the 70–80% test bin, boosting predicted 74.84% versus 71.49% observed across 242 clients. No recalibration was fitted. Sparse extremes warrant caution.

Validation permutation importance (three shuffles per feature) ranked September status first, reducing AP by 0.201 on average, followed by September statement (0.011) and limit (0.010). This measures model reliance, not individual reasons or causal effects.

## Illustrative economics

Assume constant exposure at default (EAD) of NT$10,000 and loss given default (LGD) of 40%. Gross expected loss before intervention = sum of PD × EAD × LGD. The four reporting bands below are separate from the review rule.

|Predicted PD|Clients|Mean PD|Observed default|Illustrative gross loss NT$|
|---|---:|---:|---:|---:|
|Under 10%|1,724|6.92%|6.90%|477,276|
|10 to under 30%|2,920|16.61%|16.40%|1,940,112|
|30 to under 60%|769|40.89%|41.74%|1,257,712|
|60% and over|587|71.29%|69.51%|1,673,998|

Suppose review prevents half the default loss and unnecessary review costs NT$500. Miss cost M = EAD × LGD × preventable fraction = NT$2,000. Compare policies using avoidable cost FN × M + FP × 500. This excludes unavoidable loss and assumes no extra cost for a true alert. With calibrated PD the break-even cutoff is 500/(500+2000) = 20%. Searching validation in one-point increments including flag-none and breaking ties toward lower cutoffs yielded 19%. Test cost was NT$1,424,500 versus NT$2,654,000 flagging nobody and NT$2,336,500 flagging everybody. These differences are hypothetical. Intervention efficacy is unobserved.

At 20% LGD and 25% prevention the validation cutoff rises to 45% (801 misses, 286 false alerts). At 60% LGD and 75% prevention it falls to 11% (152 misses, 2,811 false alerts). Doubling only false-alert cost to NT$1,000 raises it to 35% (672 misses, 482 false alerts). Compare policies within each scenario. Results cannot establish realized savings.

## Interview and governance

**Why not deploy this?** One historical Taiwanese cohort cannot validate current Indian or Amex portfolios. A random split measures same-cohort performance. Require out-of-time and external validation, fresh calibration, drift monitoring, a capacity study and a controlled intervention trial.

**Does removing demographics ensure fairness?** No. Limits and payment patterns may proxy protected characteristics. At the base rule, false-positive rates by UCI sex code were 533/1,761 (30.3%) and 728/2,912 (25.0%). Investigate the gap with uncertainty estimates and intersectional audits. Require qualified human review, documentation, appeal and override processes. Never automate lending actions here.

**Why can better ranking mean lower precision?** The selected rule reviews more people. AP compares ranking over many cutoffs. Precision measures the proportion defaulting among those flagged at one cutoff.

