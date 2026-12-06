import pandas as pd
from pathlib import Path
from utils.db import init_db, load_reports

SIM_PATH = Path(__file__).resolve().parent.parent / "data" / "simulated_reports.csv"
COLS = ["created_at", "brand_name", "generic_name", "dose", "age",
        "gender", "location", "symptom", "severity"]
AGE_BINS = [0, 17, 30, 45, 60, 120]
AGE_LABELS = ["0-17", "18-30", "31-45", "46-60", "60+"]


def load_all() -> pd.DataFrame:
    """Simulated reports (from CSV in the repo) + live reports (SQLite)."""
    init_db()
    frames = []
    if SIM_PATH.exists():
        sim = pd.read_csv(SIM_PATH)[COLS]
        sim["source"] = "simulated"
        frames.append(sim)
    live = load_reports()
    if not live.empty:
        live = live[COLS].copy()
        live["source"] = "live"
        frames.append(live)
    if not frames:
        return pd.DataFrame(columns=COLS + ["source", "age_group"])
    df = pd.concat(frames, ignore_index=True)
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["age_group"] = pd.cut(df["age"], bins=AGE_BINS, labels=AGE_LABELS)
    return df
