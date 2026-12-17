# Model card: Halden Credit complaint router

**Model:** TF-IDF (unigrams, 20,000 features, min_df 2, sublinear TF) with logistic regression (C = 10, seed 42).

## Intended use
Suggest one of eight desks for an English free-text customer complaint. Staff can override it. Low-confidence cases should go to human review (proposed, not yet built).

## Data
- 20,000 complaints from the public CFPB database, received 1 September 2023 to 31 March 2024; 16,000 used for training and 4,000 held out.
- Filtered for narrative presence and length; duplicate texts and a few rows with personal-data patterns removed. Personal details appear as XXXX.
- Only consumers who chose to publish a narrative are represented. These are US complaints, not a sample of all customers.
- Imbalanced: Credit reporting is 60.4%; Other lending is 1.5%.

## Metrics
| Evaluation | Accuracy | Macro-F1 |
|---|---|---|
| Held-out (n = 4,000) | 0.860 | 0.748 |
| Grouped split, no shared openings (n = 4,000) | 0.859 | 0.743 |
| eval-40, 5 per desk (n = 40) | 0.700 | 0.704 |
| Later period, November to December 2025 (n = 2,000) | 0.816 | 0.696 |

C was chosen on the held-out split, so that score may be slightly optimistic.

## Drift finding
Scores fell on the later period: accuracy by 4.4 points and macro-F1 by 5.2. Median length rose from 776 characters (held-out) to 965. Credit reporting's share fell from 60.4% to 53.6%, and Bank and transfers rose from 9.9% to 14.4%. Macro-F1 stays above the 0.65 alert level, but the fall is large enough to watch. This check does not show which change caused it.

## Known failure modes
- Most confused pairs: Credit reporting and Debt collection, Credit reporting and Cards, Cards and Bank and transfers.
- Small desks are weaker, especially Other lending and Vehicle loan.
- The six injection attacks were run against the LLM router only. This model does not follow instructions, but planted words could still change its prediction; that was not tested.

## Out-of-scope uses
- Making any decision about a customer, such as redress, credit or complaint outcome.
- Routing legal threats or urgent cases without human oversight.
- Non-English or non-US complaints without fresh testing.
