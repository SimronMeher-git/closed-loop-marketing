# Foldlight V2 | Technical and commercial validation
30 December 2026 · Builder regression · Independent revalidation subsequently completed

## Release position

Independent revalidation was reported complete before publication. The 44 original and 112 additional invalid input checks total 156. V1 market.jsonl and benchmark.csv passed byte-level SHA-256 checks. V2 builds a separate combined register.

| Base case | V1 | V2 | Change |
|---|---:|---:|---:|
| Equal-lot spend | ₹5,54,018 | ₹5,54,018 | ₹0 |
| Equal-lot designs / sold | 9 / 51 | 9 / 51 | 0 |
| Equal-lot revenue | ₹6,89,433 | ₹6,89,433 | ₹0 |
| Equal-lot GC | ₹1,33,823 | ₹1,33,823 | ₹0 |
| Equal-lot post-fee | ₹31,734 | ₹31,734 | ₹0 |
| Optimized spend | ₹5,98,097 | ₹5,98,097 | ₹0 |
| Optimized designs / sold | 6 / 69 | 6 / 69 | 0 |
| Optimized revenue | ₹8,29,461 | ₹8,29,461 | ₹0 |
| Optimized GC | ₹1,76,084 | ₹1,76,084 | ₹0 |
| Optimized post-fee | ₹70,904 | ₹70,904 | ₹0 |

GC of ₹1,76,083.74 minus 69 × ₹220 displacement and ₹90,000 fixed allowance produces ₹70,903.74. No carry on a sold-out opening lot. Fold paid ₹10,440.50, net ₹10,136.41, cost ₹7,496.20, variable expenses ₹697.50 and unit GC ₹1,942.71. Rounding is for display.

## Evidence and tests

Run sh verify.sh with the dependencies in README.md. See test-results.txt for output. Generated plans.csv covers 72 SKU rows for the original policies, policies.csv compares all three and fixed.csv records downside results.

- test.js reran original plan checks, original dataset validation, supplier scores and exhaustive ₹1 lakh comparison. The prior printed count of 48 was inaccurate. There were 11 original inputs times four invalid values, hence 44 actual checks. The loop now explicitly targets the original fields because 9,999 is valid for some new inputs. regression.js additionally rejects 112 invalid cases for 28 inputs using both range endpoints exceeded, null and NaN.
- Three presets × four suppliers × two original policies passed 24 recalculations. Twelve additional greedy scenarios passed budget, capacity, eligibility, MOQ and objective comparisons. The ₹6 lakh greedy result rounds to ₹5,73,418 spend, ₹1,69,980 GC and ₹65,680 after fees. See policies.csv for the common-cap tie.
- milp.py uses SciPy/HiGHS binary SKU-quantity choices with one choice at most per design, capacity and line-rounded cost bounds. All 17 V2 cases match the dynamic program within ₹0.00001, including a zero-buy case. They share the exported cost and demand inputs. The original independent reviewer's exact 17 configurations were unavailable. This is a separate solver comparison on new cases, not a second reviewer sign-off.
- ₹1 lakh and ₹3 lakh defer at −₹62,206 and −₹5,467. ₹6 lakh approves conditionally. Stress defers. Missing readiness and premature commitment defer. Beryl at day 90 requires revision and clears day 95. Tests include invalid MOQ, capacity, target and inspection length.
- Frozen Base preserved ₹5,98,096.60 spend and original row values across shocks. All five expected sales, leftovers and rounded post-fee values matched. Tests included zero capture, 60-day carrying charges, higher discount, invalid discount and immutable inputs.
- The cost bridge checks a changed rate, purity, procurement, metal loss, recovery, rework, packaging, freight, stone, selling rate and tax against separately composed arithmetic. Full recovery eliminates incremental scrap charge.
- The normalized extension has 42 distinct new card titles with valid dates, price, weight, source domain and category evidence. Catalogue tags do not confirm individual diamond specifications. See Sources.md for direct-access limitations.

## Browser evidence

Chromium 133.0.6943.0, headless Linux, using Playwright and the @sparticuz/chromium 133 executable. Set CHROME to the installed browser path or use Playwright Chromium. Original smoke tests passed at 375×850 and 1440×850. Fresh qa.py runs passed at 1440×900, 1280×800 and 390×844. See evidence/browser.json and 30 full-page PNGs. Numeric suffixes 0–6 follow navigation order. Late, loss and board identify alternate states.

The tests exercised all seven screens, filters, ranking changes, concept gates, all presets, form application, draft warning, blocked freeze, timing correction, tab persistence, reset and launch status, frozen results, invalid discount and the standalone board. No recorded browser errors or unintended document overflow. Wide tables use local horizontal scrolling. Spot inspection covered the desktop board and mobile Finance screen. This is viewport emulation, with no claim about physical devices, Safari, Firefox or assistive technology.

All 243 source anchors passed syntax, HTTPS host and nonempty label checks. Live destination health remains unconfirmed. Direct reopening of most new catalogue links was blocked or inconclusive. No live purchase, actual procurement, manufactured design, supplier acceptance, real customer demand or audited financial performance is claimed.
