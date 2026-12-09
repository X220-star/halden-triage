# Triage Routing Memo — Tier C Summary

## 1. Key Findings (`eval40.csv`, n = 40)

| Router | Accuracy | Macro-F1 | Misroutes per 1,000 |
| :--- | :---: | :---: | :---: |
| Classical (`TF-IDF+LR`) | 0.600 | 0.579 | 400.0 |
| LLM (`gemini-flash-lite-latest`) | 0.700 | 0.694 | 300.0 |

* **Lift over classical baseline:** Switching from `TF-IDF+LR` to `gemini-flash-lite-latest` improved accuracy by **+0.100** (+10 percentage points) and Macro-F1 by **+0.115**, reducing estimated misroutes by **100 per 1,000 complaints** (from 400.0 to 300.0).
* **Dataset & data-quality context (`audit.csv`):** The majority desk (`Credit reporting`) accounts for `0.6043` of rows, narrative length has a median of `790.0` characters and a 99th percentile of `4826.02` characters, `XXXX` redaction masking appears at a `0.8495` rate, and `5174` rows share duplicate first-60-character prefixes.
* **Prompt failure & fix (`gate/gate.md`, Complaint `7553293`):** On a dispute involving a purchase paid via `Cash App` with no card mentioned, the baseline prompt predicted `Cards` instead of `Bank and transfers`. Adding explicit desk definitions and a tie-break rule for money-transfer/payment apps routed the case to `Bank and transfers` in one verification call (`49` total calls logged in `results/call_count.json`).

## 2. Recommendation & Next Steps

* **Recommended routing posture:** Use the LLM router (`gemini-flash-lite-latest`) with the refined desk definitions and payment-channel tie-break rules for higher macro-level desk balance (`0.694` Macro-F1 vs. `0.579`), while keeping a `300.0 per 1,000` misroute rate in mind by routing low-confidence or high-overlap cases (such as payment-app disputes, card/transfer overlaps, and collection-vs-bureau disputes) for human review.
* **Next steps:** Commit `README.md` and `memo.md` to complete Task C6, then proceed into Tier B (`B1-B3`) under explicit call-budget control.

## Tier B4 — Deployment Recommendation

- **Recommended Router:** Recommend the classical **TF-IDF + LogisticRegression** router as the primary production router (paired with targeted escalation/review for low-confidence or high-risk complaints). It has zero marginal cost per complaint, is not bottlenecked by free-tier daily API request caps during volume spikes, and avoids direct prompt-injection or manipulative instructions embedded inside complaint narratives.
- **Reversing Number & Threshold:** I would switch primary routing to the LLM router if the LLM router's **macro-F1** on a larger held-out test set exceeds the classical router's **macro-F1 by more than +0.05**, or if the classical router's **macro-F1** drops **below 0.55** on newer complaint data.
- **Who Is Hurt When It Fails:** Customers whose complaints wait in the wrong queue experience delayed resolution, specialist desks waste time on misrouted cases, and—when an LLM router is used—customers whose complaints contain manipulative text or instructions face routing or workflow manipulation risks.
