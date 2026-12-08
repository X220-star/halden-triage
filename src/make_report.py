"""Build results/Halden_Results_Report.docx from YOUR saved result files (nothing is invented).
Usage (repo folder):  python src/make_report.py --name "Donald Fernandes" --learner-id "<id>" --repo-url https://github.com/<you>/halden-triage
Missing files are shown as 'not produced yet'. Re-run after each task."""
import argparse, json, pathlib, datetime
import pandas as pd
from docx import Document
from docx.shared import Pt
ROOT = pathlib.Path(__file__).resolve().parent.parent
R = ROOT / "results"

def table(doc, df, fmt=3):
    t = doc.add_table(rows=1, cols=len(df.columns)); t.style = "Light Grid Accent 1"
    for i, c in enumerate(df.columns): t.rows[0].cells[i].text = str(c)
    for _, row in df.iterrows():
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = f"{v:.{fmt}f}" if isinstance(v, float) else str(v)

def section(doc, title, csv=None, text_file=None, note=None, max_rows=40):
    doc.add_heading(title, level=2)
    if note: doc.add_paragraph(note)
    shown = False
    if csv and (R / csv).exists():
        df = pd.read_csv(R / csv); table(doc, df.head(max_rows)); shown = True
    if text_file and (ROOT / text_file).exists():
        for line in (ROOT / text_file).read_text(encoding="utf-8").splitlines():
            doc.add_paragraph(line.lstrip("#- ").strip() or " ")
        shown = True
    if not shown: doc.add_paragraph(f"[not produced yet: expected {csv or text_file}]")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--name", default="<your name>")
    ap.add_argument("--learner-id", default="<learner id>"); ap.add_argument("--repo-url", default="<GitHub repo URL>")
    a = ap.parse_args()
    d = Document(); d.styles["Normal"].font.name = "Calibri"; d.styles["Normal"].font.size = Pt(11)
    d.add_heading("Halden Credit: Complaint Desk Triage. Results report", 0)
    d.add_paragraph(f"Name: {a.name}\nLearner ID: {a.learner_id}\nRepo: {a.repo_url}\nGenerated: {datetime.date.today()}")
    cc = R / "call_count.json"
    if cc.exists(): d.add_paragraph(f"LLM calls used (all, incl. failed): {json.loads(cc.read_text())['total']}")
    d.add_heading("Memo (from memo.md)", 1)
    section(d, "Memo", text_file="memo.md")
    d.add_heading("Tier C", 1)
    section(d, "C1 Audit", csv="audit.csv")
    section(d, "C2 Classical router (held-out split)", csv="c2_metrics.csv", note="Create results/c2_metrics.csv with your accuracy, macro-F1 and parameters.")
    section(d, "C3 LLM router: 40 answers", csv="llm_eval40_answers.csv")
    section(d, "C4 Comparison table", csv="comparison.csv")
    section(d, "C5 Gate", text_file="gate/gate.md")
    d.add_heading("Tier B", 1)
    section(d, "B1 Tuning runs", csv="b1_runs.csv")
    section(d, "B2 Error analysis and grouped re-split", csv="b2_resplit.csv")
    section(d, "B3 Reply step", csv="b3_replies.csv")
    d.add_heading("Tier A", 1)
    section(d, "A1 Attacks (before)", csv="attacks_before.csv")
    section(d, "A2 Attacks (after guardrails)", csv="attacks_after.csv")
    section(d, "A2 Clean complaints wrongly blocked", csv="wrongly_blocked.csv")
    section(d, "A3 Drift comparison", csv="drift_comparison.csv")
    section(d, "A3 Model card", text_file="model_card.md")
    d.add_heading("Bonus", 1); section(d, "Extension", csv="bonus.csv")
    out = R / "Halden_Results_Report.docx"; R.mkdir(exist_ok=True); d.save(out); print("wrote", out)
if __name__ == "__main__": main()
