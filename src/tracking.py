"""MLflow set-up. Uses a proper file URI so it also works on Windows paths with spaces."""
import mlflow, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
def init(experiment="halden-triage"):
    mlflow.set_tracking_uri(f"sqlite:///{(ROOT / 'mlflow.db').as_posix()}")
    mlflow.set_experiment(experiment)
# View runs (from the repo folder):  python -m mlflow ui --backend-store-uri ./mlruns
