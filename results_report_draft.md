### Halden Credit: Complaint Desk Triage. Results report
* **Name:** <your name>
* **Learner ID:** donaldferns04@gmail.com
* **Repo:** <GitHub repo URL>
* **Generated:** 2026-12-10

#### Memo (from memo.md)
##### Halden Credit: Complaint Desk Triage (one page max)
###### Situation
Halden Credit routes customer complaints across eight desks (Credit reporting, Debt collection, Cards, Bank and transfers, Mortgage, Student loan, Vehicle loan, and Other lending), where misrouted complaints sit in a re-route queue while the customer response clock runs. On the 20,000-row sample (audit.csv), Credit reporting makes up 0.6043 of rows, narrative length has a median of 790.0 characters (4,826.02 at the 99th percentile), XXXX redaction masking appears at 0.8495, and 973 groups share identical opening 60-character prefixes out of 15,654 unique groups (led by a 668-row FCRA template). Using accuracy alone can mislead because majority-desk volume inflates scores while small desks (Other lending at ~1.5% on natural traffic vs. 12.5% per desk on eval40.csv) face higher relative error risk.

###### What I Built
* Built a classical TF-IDF + LogisticRegression router (16,000 stratified training rows, SEED = 42) and ran single-change MLflow experiments (B1_baseline, B1_balanced, B1_bigrams, and winner B1_C_10 with C = 10.0), evaluated on both eval40.csv (n = 40, 5 per desk) and held-out splits (n = 4,000).
* Built a prompted LLM router (gemini-flash-lite-latest in gate/gate.md) with explicit desk definitions and a payment-channel tie-break rule (resolving payment-app disputes such as Cash App complaints from being sent to Cards instead of Bank and transfers).
* Audited confused pairs and ran a zero-overlap StratifiedGroupKFold check on narrative[:60].str.lower().str.strip() (B2), alongside drafting B3 JSON holding-reply setup and Tier B/A tracking.

###### Results
| Router | Eval Slice | Accuracy | Macro-F1 | Misroutes / 1,000 |
| ------ | ------ | ------ | ------ | ------ |
| Classical Baseline (TF-IDF+LR, C=1.0) | eval40 (n = 40) | 0.625 | 0.640 | 375.0 |
| Classical Winner (B1_C_10, C=10.0) | eval40 (n = 40) | 0.700 | 0.704 | 300.0 |
| LLM Router (gemini-flash-lite-latest) | eval40 (n = 40) | 0.700 | 0.694 | 300.0 |
| Classical Winner (B1_C_10, stratified split) | Held-out test (n = 4,000) | 0.8598 | 0.7482 | 140.2 |
| Classical Winner (B1_C_10, 0-overlap grouped split) | Grouped test (n = 4,000) | 0.8590 | 0.7429 | 141.0 |

* **Business observation:** Tuning C=10.0 cut misroutes on eval40 from 375.0 to 300.0 per 1,000 complaints, matching gemini-flash-lite-latest (0.700 accuracy, 300.0 misroutes/1,000) while slightly edging it on Macro-F1 (0.704 vs. 0.694). Because eval40 balances all eight desks equally (5 each), its 300.0 misroutes/1,000 overstates natural-traffic misroutes compared to the n = 4,000 held-out split (0.8598 accuracy, ~140.2 misroutes/1,000). For example, if Halden receives an assumed 1,000 complaints/day, a 140.2 per 1,000 rate (or 300.0 on a balanced slice) puts roughly 140 (or 300) complaints into the re-route queue each day while the response clock runs.
* **Grouped split & error findings:** Enforcing zero 60-character prefix overlap shifted n = 4,000 scores by only -0.0008 accuracy (0.8598 to 0.8590) and -0.0053 Macro-F1 (0.7482 to 0.7429), indicating minimal template memorization. Top error pairs on n = 4,000 were Credit reporting <-> Debt collection (198 errors), Credit reporting <-> Cards (81 errors), and Cards <-> Bank and transfers (70 errors).
