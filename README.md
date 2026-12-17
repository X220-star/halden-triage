# Halden Credit: Complaint Desk Triage

Customer complaint triage benchmark evaluating a classical TF-IDF + LogisticRegression router against a prompted LLM router (`gemini-flash-lite-latest`) across Halden Credit's eight desks (*Credit reporting*, *Debt collection*, *Cards*, *Bank and transfers*, *Mortgage*, *Student loan*, *Vehicle loan*, and *Other lending*), along with B2 leakage/error checks, B3 JSON holding replies, Tier A guardrails, drift analysis, and a model card.

## Repository Structure
- `halden_triage.ipynb`: End-to-end notebook covering dataset audit and splits, classical baseline and tuned runs (`B1`), LLM evaluation and gate checks (`C3`–`C5`), error analysis and grouped re-split (`B2`), JSON holding replies (`B3`), and Tier A guardrails/drift (`A1`–`A3`).
- `src/`: Helper modules including `config.py` and `llm_utils.py` (call logging, caching, and budget guard).
- `results/`: Saved evaluation and run outputs (`audit.csv`, `cm_c2.csv`, `eval40.csv`, `llm_eval40_answers.csv`, `comparison.csv`, `b1_runs.csv`, `b2_resplit.csv`, `attacks_before.csv`, `attacks_after.csv`, `eval40_false_blocks.csv`, `drift_mix.csv`, `call_count.json`, and `llm_cache.jsonl`).
- `gate/gate.md`: Task C5 prompt critique and single-case verification for complaint `7553293`.
- `memo.md` & `model_card.md`: Operational triage memo and router model card.
- `mlruns/`: MLflow tracking artifacts (`halden-triage` experiment).

## Setup & Usage
1. Create and activate the virtual environment (`.venv`) and install dependencies from `requirements.txt` / `pyproject.toml`.
2. Add your API key in a local `.env` file (never commit `.env`).
3. Run cells in `halden_triage.ipynb` using the `.venv` kernel (avoid re-running live LLM cells unnecessarily to preserve call budget).

## Call Log & Approved Exception Note
- **Call Budget & Usage:** `203` total LLM calls logged against the Tier A cap of `205` (`APPROVED_EXTRA = 55` in `src/config.py`).
- **Caching & Provider Limits:** Earlier uncached/failed call issues were resolved with request/error handling and output caching (`results/llm_cache.jsonl`). If a provider hits its daily rate limit, switch to a configured second provider (such as Groq or Google AI Studio) rather than creating a new account.
