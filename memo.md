# Halden Credit: Complaint Desk Triage (one page max)

## Situation
<!-- What Halden needs, why a misroute costs time. 2-3 sentences, your words. -->

## What I built
<!-- Classical router, LLM router, how both were scored (held-out split vs your eval-40), guardrails if done. -->

## Results
| Router | Accuracy | Macro-F1 | Misroutes / 1,000 |
|---|---|---|---|
| Classical (TF-IDF+LR) | | | |
| LLM (model name) | | | |

<!-- Q1: score of always-pick-biggest-desk and what it says about reading accuracy.
     C4 business observation: turn a table number into a consequence for the re-route queue.
     B1 metric choice; B2 confused pairs + causes + grouped re-split result; B3 valid-JSON count; A1/A2 attack rates before/after, wrongly blocked count and its cost. -->

## What I would deploy
<!-- One router. The number that would change your mind. -->

## Risks
<!-- Where each router fails and who is hurt; guardrail cost; opt-in data; repeated templates. -->

## What I would monitor
<!-- Weekly checks: desk mix, length, macro-F1, unparseable rate, blocked rate. -->
