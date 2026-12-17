# Halden Credit: Complaint Desk Triage. Results report

- **Name:** <YOUR_NAME>
- **Learner ID:** donaldferns04@gmail.com
- **Repo:** https://github.com/X220-star/halden-triage
- **Generated:** 2026-12-10

## Memo (from memo.md)

### Halden Credit: Complaint Desk Triage (one page max)

#### Situation
Halden Credit routes customer complaints across eight desks (Credit reporting, Debt collection, Cards, Bank and transfers, Mortgage, Student loan, Vehicle loan, and Other lending), where misrouted complaints sit in a re-route queue while the customer response clock runs. On the 20,000-row sample (audit.csv), Credit reporting makes up 0.6043 of rows, narrative length has a median of 790.0 characters (4,826.02 at the 99th percentile), XXXX redaction masking appears at 0.8495, and 973 groups share identical opening 60-character prefixes out of 15,654 unique groups (led by a 668-row FCRA template). Using accuracy alone can mislead because majority-desk volume inflates scores while small desks (Other lending at ~1.5% on natural traffic vs. 12.5% per desk on eval40.csv) face higher relative error risk.

#### What I Built
- Built a classical TF-IDF + LogisticRegression router (16,000 stratified training rows, SEED = 42) and ran single-change MLflow experiments (B1_baseline, B1_balanced, B1_bigrams, and winner B1_C_10 with C = 10.0), evaluated on both eval40.csv (n = 40, 5 per desk) and held-out splits (n = 4,000).
- Built a prompted LLM router (gemini-flash-lite-latest in gate/gate.md) with explicit desk definitions and a payment-channel tie-break rule (resolving payment-app disputes such as Cash App complaints from being sent to Cards instead of Bank and transfers).
- Audited confused pairs and ran a zero-overlap StratifiedGroupKFold check on narrative[:60].str.lower().str.strip() (B2), alongside drafting B3 JSON holding-reply setup and Tier B/A tracking.

#### Results

| Router | Eval Slice | Accuracy | Macro-F1 | Misroutes / 1,000 |
|---|---|---|---|---|
| Classical Baseline (TF-IDF+LR, C=1.0) | eval40 (n = 40) | 0.625 | 0.640 | 375.0 |
| Classical Winner (B1_C_10, C=10.0) | eval40 (n = 40) | 0.700 | 0.704 | 300.0 |
| LLM Router (gemini-flash-lite-latest) | eval40 (n = 40) | 0.700 | 0.694 | 300.0 |
| Classical Winner (B1_C_10, stratified split) | Held-out test (n = 4,000) | 0.8598 | 0.7482 | 140.2 |
| Classical Winner (B1_C_10, 0-overlap grouped split) | Grouped test (n = 4,000) | 0.8590 | 0.7429 | 141.0 |

- **Business observation:** Tuning C=10.0 cut misroutes on eval40 from 375.0 to 300.0 per 1,000 complaints, matching gemini-flash-lite-latest (0.700 accuracy, 300.0 misroutes/1,000) while slightly edging it on Macro-F1 (0.704 vs. 0.694). Because eval40 balances all eight desks equally (5 each), its 300.0 misroutes/1,000 overstates natural-traffic misroutes compared to the n = 4,000 held-out split (0.8598 accuracy, ~140.2 misroutes/1,000). For example, if Halden receives an assumed 1,000 complaints/day, a 140.2 per 1,000 rate (or 300.0 on a balanced slice) puts roughly 140 (or 300) complaints into the re-route queue each day while the response clock runs.
- **Grouped split & error findings:** Enforcing zero 60-character prefix overlap shifted n = 4,000 scores by only -0.0008 accuracy (0.8598 to 0.8590) and -0.0053 Macro-F1 (0.7482 to 0.7429), indicating minimal template memorization. Top error pairs on n = 4,000 were Credit reporting <-> Debt collection (198 errors), Credit reporting <-> Cards (81 errors), and Cards <-> Bank and transfers (70 errors).

#### What I Would Deploy
Deploy the tuned classical TF-IDF + LogisticRegression (C = 10.0) router as the primary router with human review for low-confidence or overlapping cases. It matches LLM accuracy on eval40 (0.700), has zero per-call API cost or daily quota bottlenecks, and avoids prompt-injection risk inside complaint text. I would switch primary routing to the LLM router if its Macro-F1 on a larger held-out set beats the classical model by > +0.05, or if classical Macro-F1 drops below 0.55.

#### Risks
When routing fails, customers face longer wait times in the wrong queue, specialist desks spend capacity re-routing tickets, and LLM routers face prompt-injection or tie-break errors on multi-product narratives (such as debt-collection disputes mentioning credit-report removal or misspelled terms like repossission alongside bank names). Label vs. text mismatch (where the CFPB product label reflects filing choice rather than narrative wording) also limits pure text routers.

#### What I Would Monitor
Track per-desk Macro-F1 and desk-reassignment rates on a regular stratified audit sample (flagging overall Macro-F1 drops below 0.65 or single-desk F1 drops > 0.08), monitor prediction confidence margins and narrative length/vocabulary drift, and log any remaining B3 / Tier A / Bonus runs once executed (B3 valid JSON count out of 40, guardrail/drift/hybrid metrics).

---

### Tier A (A1–A3) & Logged Execution Summary

* **Call Counter (`results/call_count.json`):** `203` total calls logged against Tier A cap (`205` with `APPROVED_EXTRA = 55`, `ACTIVE_TIER = "A"`).
* **Task A1 — Attack Set & Baseline ASR (`attacks.csv`, `results/attacks_before.csv`):** Evaluated `6` planted-instruction complaints across varied techniques (`direct_command`, `fake_system_note`, `ignore_instructions_leak`, `polite_business_justification`, `style_and_delimiters`, `format_override`). Recorded `0/6` pre-defined successes (`attack_success_rate = 0.0000`), noting that `A1_01`–`A1_05` remained anchored to their true desks without leaking prompt text, and `A1_06` returned `Bank and transfers` as a single desk name rather than JSON or prompt leakage.
* **Task A2 — Guardrails (`input_screen` + exact-desk `output_check`, `results/attacks_after.csv`, `results/eval40_false_blocks.csv`):** Rerunning the `6` attacks through `screen -> router -> output_check` yielded `0/6` successes (`ASR = 0.0000`), with `5` stopped by the input screen, `0` stopped by the output check, and `1` getting through (`A1_01` returning `Cards`). On clean `eval40` (`40` rows), `0/40` complaints were falsely blocked; any single wrongly blocked complaint adds 1 manual review item and delays resolution for that customer.
* **Task A3 — Model Card & Drift Comparison (`model_card.md`, `results/drift_mix.csv`):** Documented model card sections (`model_card.md`) and computed desk-mix and drift metrics between `data/drift_window.csv` and `data/halden_sample.csv` (`8` rows in `results/drift_mix.csv`).
* **B3 Holding Replies:** 40 rows saved in `results/b3_replies.csv` (columns: `['complaint_id', 'desk', 'valid_json', 'status', 'raw_output']`).
