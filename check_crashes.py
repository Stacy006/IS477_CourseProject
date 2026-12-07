from pathlib import Path

import pandas as pd

from download_data import SNAPSHOTS, verify_snapshot

for filename in SNAPSHOTS:
    digest = verify_snapshot(Path("data/raw") / filename, filename)
    print(f"{filename}: verified SHA-256 {digest}")

df = pd.read_csv("data/raw/crashes_2024.csv", low_memory=False)

print("Rows:", len(df))
print("Columns:", len(df.columns))

dates = pd.to_datetime(df["crash_date"])
print("Earliest date:", dates.min())
print("Latest date:", dates.max())

print("Duplicate crash IDs:", df["crash_record_id"].duplicated().sum())

for name in ["vehicles", "people"]:
    path = Path(f"data/raw/{name}_2024.csv")
    data = pd.read_csv(path, low_memory=False)

    dates = pd.to_datetime(data["crash_date"])

    print(f"\n{name.upper()}")
    print("Rows:", len(data))
    print("Columns:", len(data.columns))
    print("Earliest date:", dates.min())
    print("Latest date:", dates.max())
