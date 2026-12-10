# Halden Financial — Complaint Triage Memo

## Situation
Halden Financial receives customer complaints across 8 specialist desks (`Credit reporting`, `Debt collection`, `Cards`, `Bank and transfers`, `Mortgages`, `Student loans`, `Vehicle loan`, and `Other lending`). On the 20,000-row sample (`audit.csv`), `Credit reporting` accounts for 60.4% of volume, narrative length has a median of 790 characters (99th percentile: 4,826 characters), `XXXX` PII redaction appears in 85.0% of rows, and 973 opening 60-character prefixes repeat across multiple complaints (led by a 668-row FCRA template). Manual routing delays resolution, while naive accuracy can look high simply by favoring the majority desk.

## What I Built
- **Classical Baseline & Tuned Router (`TF-IDF + LogisticRegression`):** Trained on 16,000 stratified narratives (`SEED = 42`, `max_features = 20,000`, `min_df = 2`, `sublinear_tf = True`) and tuned via single-change MLflow experiments (`B1_baseline`, `B1_balanced`, `B1_bigrams`, and winner `B1_C_10` with `C = 10.0`).
- **Prompted LLM Router (`gemini-flash-lite-latest`):** Built a structured zero-shot prompt (`gate/gate.md`) with explicit desk definitions and a payment-channel tie-break rule (fixing payment-app misroutes such as `Cash App` complaints being sent to `Cards` instead of `Bank and transfers`), evaluated on a balanced 40-row test slice (`eval40.csv`, 5 complaints per desk).
- **Leakage & Error Checks (`B2`):** Audited top confused pairs and verified template generalization using `StratifiedGroupKFold` grouped on `narrative[:60].lower().strip()` with zero group overlap.

## Results
| Router | Eval Slice | Accuracy | Macro-F1 | Misroutes / 1,000 |
| :--- | :---: | :---: | :---: | :---: |
| Classical Baseline (`TF-IDF+LR`, `C=1.0`) | `eval40` (n = 40) | 0.625 | 0.640 | 375.0 |
| Classical Winner (`B1_C_10`, `C=10.0`) | `eval40` (n = 40) | 0.700 | 0.704 | 300.0 |
| LLM Router (`gemini-flash-lite-latest`) | `eval40` (n = 40) | 0.700 | 0.694 | 300.0 |
| Classical Winner (`B1_C_10`, stratified split) | 20% test (n = 4,000) | 0.8598 | 0.7482 | 140.2 |
| Classical Winner (`B1_C_10`, 0-overlap grouped split) | Grouped test (n = 4,000) | 0.8590 | 0.7429 | 141.0 |

- **Classical vs. LLM on `eval40`:** Tuning `C=10.0` lifted classical performance from `0.625` accuracy / `0.640` macro-F1 to `0.700` accuracy / `0.704` macro-F1—matching `gemini-flash-lite-latest` on accuracy (`0.700`, `300` misroutes per 1,000) and slightly edging it on macro-F1 (`0.704` vs. `0.694`).
- **Template & Error Findings (`B2`):** Enforcing zero 60-character prefix overlap shifted held-out performance by only `-0.0008` accuracy (`0.8598 -> 0.8590`) and `-0.0053` macro-F1 (`0.7482 -> 0.7429`), confirming the model relies on broader complaint vocabulary rather than memorized opening templates. Top error pairs on `n = 4,000` were `Credit reporting <-> Debt collection` (198 errors), `Credit reporting <-> Cards` (81 errors), and `Cards <-> Bank and transfers` (70 errors).

## What I Would Deploy
- **Primary Production Router:** Deploy the tuned classical **`TF-IDF + LogisticRegression` (`C = 10.0`)** model as the primary production router, paired with human-review escalation for low-confidence predictions or high-overlap boundary cases. It matches the LLM's accuracy (`0.700`) and macro-F1 (`0.704` vs. `0.694`) on `eval40` at near-zero marginal inference cost, sub-millisecond latency, no external API rate-limit bottlenecks, and zero exposure to prompt-injection attacks inside customer narratives.
- **Reversing Threshold:** Switch primary routing to an LLM router (or hybrid LLM fallback) if the LLM's **macro-F1** on a larger held-out audit (`n >= 200`) exceeds the classical model's **macro-F1 by more than +0.05**, or if classical **macro-F1 drops below 0.55** under production drift.

## Risks
- **Who Is Hurt When Routing Fails:** Customers wait longer for resolution when complaints sit in the wrong queue, specialist desks lose capacity triaging misrouted tickets, and—if an LLM router is exposed directly to untrusted complaint text—customers whose narratives contain adversarial or manipulative instructions create routing and workflow manipulation risks.
- **Boundary Overlap & Long-Tail Desks:** Multi-product narratives (e.g., credit reporting disputes citing debt-collection statutes, or payment-app disputes involving bank transfers vs. cards) remain the dominant error source, and smaller desks (`Other lending`, `Vehicle loan`) are most vulnerable if accuracy rather than macro-F1 governs model updates.

## What I Would Monitor
- **Weekly Per-Desk Macro-F1 & Re-Route Rate:** Track human desk-transfer/reassignment rates across all 8 desks (especially `Credit reporting <-> Debt collection` and `Cards <-> Bank and transfers`) on a stratified weekly audit sample (`n >= 200`), triggering retraining or threshold review if overall macro-F1 falls below `0.65` or any single desk's F1 drops by more than `0.08`.
- **Confidence Calibration & Input Drift:** Log predicted probability margins (`top1 - top2`), narrative length distributions, and new merchant/product vocabulary shifts to catch distribution drift early without relying on unverified overall accuracy.
