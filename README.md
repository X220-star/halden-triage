# Halden Credit: Complaint Desk Triage

Customer complaint triage benchmark comparing a classical **TF-IDF + Logistic Regression (`TF-IDF+LR`)** baseline against an LLM router (`gemini-flash-lite-latest`) across Halden Credit's eight desks (`Credit reporting`, `Debt collection`, `Cards`, `Bank and transfers`, `Mortgage`, `Student loan`, `Vehicle loan`, `Other lending`).

## Repository Structure

* `halden_triage.ipynb`: End-to-end Tier C notebook covering dataset audit, classical baseline training/evaluation, 40-complaint LLM benchmark, error analysis, and experiment tracking.
* `src/`: Helper modules including `llm_utils.py` (call logging and budget guard).
* `results/`: Saved benchmark outputs (`audit.csv`, `cm_c2.csv`, `eval40.csv`, `llm_eval40_answers.csv`, `comparison.csv`, `call_count.json`).
* `gate/gate.md`: Task C5 prompt critique and single-case verification for complaint `7553293`.
* `memo.md`: Short engineering/operational memo summarizing findings and recommendations.
* `mlruns/`: MLflow tracking artifacts (`halden-triage` experiment).

## Setup & Usage

1. Create and activate the virtual environment (`.venv`) and install dependencies from `requirements.txt` / `pyproject.toml`.
2. Add your API key in a local `.env` file (never commit `.env`).
3. Run cells sequentially in `halden_triage.ipynb` using the `.venv` kernel.
## Call Log & Approved Exception Note

- **Prior Issues & Fixes:** Earlier runs experienced an uncached loop and **11 failed calls** (`ok: false` in `results/call_count.json`, out of 150 total logged calls). Output caching (`results/llm_cache.jsonl`) and request/error handling have been fixed.
- **Approved Exception:** Approved a one-time exception of up to **55 additional calls** (`APPROVED_EXTRA = 55` in `src/config.py`, raising Tier B cap to 155 and Tier A cap to 205) to complete remaining Tier B and Tier A steps.
- **Caching & Provider Limits:** All remaining LLM calls use caching (`llm_call_cached`) to stay within the extended cap. If a provider hits its daily rate limit, switch to a configured second provider (such as Groq or Google AI Studio) rather than creating a new account.
