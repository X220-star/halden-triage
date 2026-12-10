"""ONE place to change provider/model. Free-tier model names change: check each provider's current list."""
PROVIDER = "gemini"                 # "gemini" | "groq" | "openrouter"
MODELS = {
    "gemini": "gemini-flash-lite-latest",     # TODO: confirm against AI Studio's current free tier
    "groq": "TODO-groq-model-id",          # TODO: copy a model id from the Groq console
    "openrouter": "TODO-model-id:free",    # TODO: must end in :free
}
# TODO Day 1: write the daily request number shown on each provider's limits screen
DAILY_LIMITS = {"gemini": 250, "groq": None, "openrouter": 50}
CALL_BUDGET = 82          # Tier C ~42 (cap 50), Tier B ~82 (cap 100), Tier A ~140 (cap 150)
HARD_CAP = 100
SEED = 42                 # your fixed seed for splits
LEARNER_ID = "donaldferns04@gmail.com"
DESKS = ["Credit reporting", "Debt collection", "Cards", "Bank and transfers",
         "Mortgage", "Student loan", "Vehicle loan", "Other lending"]

# --- Windows source folder (only used by setup_windows.ps1 to copy the data in) ---
PACK_DIR = r"C:\Users\D\Documents\Certifications\IIT - Roorkee\Classes\M6 Prototyping, Deployment & consulting\halden_data_pack"
# The notebook reads from ./data inside the repo, so a grader can run it from a clean clone.
PHASE_CAPS = {"C": 50, "B": 100, "A": 150}
ACTIVE_TIER = "B"
APPROVED_EXTRA = 0     # raise only after your TA approves extra calls
HARD_CAP = PHASE_CAPS[ACTIVE_TIER] + APPROVED_EXTRA
CALL_BUDGET = 82
