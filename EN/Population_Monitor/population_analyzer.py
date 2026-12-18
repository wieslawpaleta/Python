import json
from pathlib import Path
import pandas as pd

CACHE_FILE = Path("data/world_population.json")

def load_population_df(cache_path: Path = CACHE_FILE) -> pd.DataFrame:
    raw_records = json.loads(cache_path.read_text(encoding="utf-8"))
    df = pd.DataFrame(raw_records)

    df["year"] = pd.to_numeric(df["date"], errors="coerce")
    df["population"] = pd.to_numeric(df["value"], errors="coerce")

    