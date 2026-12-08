# Halden Credit: Complaint Desk Triage

## Setup
```
python3 -m venv .venv && source .venv/bin/activate   # Python 3.x: TODO write your version
pip install -r requirements.txt
cp .env.example .env     # add your own keys (Gemini/Groq/OpenRouter); never commit .env
```
## Run
```
python src/make_eval40.py data/eval_pool.csv <YOUR_LEARNER_ID> results/eval40.csv
jupyter nbconvert --to notebook --execute halden_triage.ipynb    # or open it and Run All
mlflow ui --backend-store-uri ./mlruns                            # view runs
```
## Layout
- `src/config.py` provider/model/seed/limits (single edit point) · `src/llm_utils.py` LLM wrapper + call counter
- `halden_triage.ipynb` all work · `results/` tables, eval40, call_count.json · `gate/` LLM task gate · `memo.md`

## Call budget
Tier TODO: used N of M calls (see `results/call_count.json`). Provider limits noted: TODO.

## Windows quick start (PowerShell, from this folder)
```
powershell -ExecutionPolicy Bypass -File .\setup_windows.ps1
.\.venv\Scripts\python.exe src\make_eval40.py data\eval_pool.csv <YOUR_LEARNER_ID> results\eval40.csv
.\.venv\Scripts\python.exe -m jupyter notebook halden_triage.ipynb
.\.venv\Scripts\python.exe -m mlflow ui --backend-store-uri ./mlruns
.\.venv\Scripts\python.exe src\make_report.py --name "<you>" --learner-id "<id>" --repo-url <url>
```
