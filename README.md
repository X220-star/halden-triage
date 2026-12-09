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
