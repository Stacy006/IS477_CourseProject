
from pathlib import Path
import pandas as pd

# Load the same preserved snapshots used by the team.
year = 2024
root = Path(__file__).resolve().parent
raw = root / "data" / "raw"
out = root / "data" / "processed"
out.mkdir(parents=True, exist_ok=True)

cols = ["crash_unit_id", "crash_record_id", "unit_no", "crash_date",
        "unit_type", "vehicle_type", "vehicle_id"]
v = pd.read_csv(raw / "vehicles_2024.csv", usecols=cols,
                dtype=str, keep_default_na=False)
c = pd.read_csv(raw / "crashes_2024.csv", usecols=["crash_record_id", "crash_date"],
                dtype=str, keep_default_na=False)
if v.empty or c.empty:
    raise ValueError("One or more input datasets are empty.")
print(f"Vehicles records: {len(v):,}")
print(f"Crashes records: {len(c):,}")

# Assess formatting on the raw input before normalizing a temporary copy.
format_counts = {}
for col in cols:
    format_counts[f"{col} whitespace changes"] = int(v[col].ne(v[col].str.strip()).sum())
for col in ["crash_record_id", "unit_type", "vehicle_type"]:
    trimmed = v[col].str.strip()
    format_counts[f"{col} capitalization changes"] = int(trimmed.ne(trimmed.str.upper()).sum())

# Normalize only in memory for comparable format and linkage checks.
for col in cols:
    v[col] = v[col].str.strip()
for col in ["crash_record_id", "unit_type", "vehicle_type"]:
    v[col] = v[col].str.upper()
c["crash_record_id"] = c["crash_record_id"].str.strip().str.upper()

# 3. Completeness: blank, UNKNOWN and N/A are counted separately.
unknown = {"UNKNOWN", "UNK", "UNABLE TO DETERMINE", "UNKNOWN/NA"}
not_applicable = {"NA", "N/A", "NOT APPLICABLE"}
results = {"Vehicle records": len(v), "Crash records": len(c)}
for col in cols:
    results[f"{col} blank"] = int(v[col].eq("").sum())
    results[f"{col} unknown"] = int(v[col].isin(unknown).sum())
    results[f"{col} N/A"] = int(v[col].isin(not_applicable).sum())

# 4. Accuracy: identifier formats and category frequencies.
unit_ok = v["crash_unit_id"].str.fullmatch(r"\d+")
crash_ok = v["crash_record_id"].str.fullmatch(r"[A-F0-9]{128}")
results["Invalid nonblank unit IDs"] = int((v["crash_unit_id"].ne("") & ~unit_ok).sum())
results["Unusual nonblank crash IDs"] = int((v["crash_record_id"].ne("") & ~crash_ok).sum())
for col in ["unit_type", "vehicle_type"]:
    v[col].value_counts().rename_axis(col).reset_index(name="count").to_csv(
        out / f"{col}_counts.csv", index=False
    )

# 5. Timeliness and consistency.
v["date_parsed"] = pd.to_datetime(v["crash_date"], errors="coerce")
results["Invalid dates in selected records"] = int(v["date_parsed"].isna().sum())
results["Dates outside selected year"] = int((v["date_parsed"].notna() & v["date_parsed"].dt.year.ne(year)).sum())
v["date_parsed"].dt.to_period("M").value_counts().sort_index().to_csv(out / "monthly_counts.csv")
v["duplicate_unit"] = v["crash_unit_id"].ne("") & v["crash_unit_id"].duplicated(keep=False)
v["duplicate_pair"] = v["crash_unit_id"].ne("") & v.duplicated(["crash_record_id", "crash_unit_id"], keep=False)
results["Rows with duplicate unit IDs"] = int(v["duplicate_unit"].sum())
results["Rows with duplicate crash-unit pairs"] = int(v["duplicate_pair"].sum())
results["Duplicate IDs in Crashes"] = int(c["crash_record_id"].duplicated().sum())
crash_dates = c.drop_duplicates("crash_record_id").set_index("crash_record_id")["crash_date"]
v["crash_link"] = v["crash_record_id"].map(crash_dates)
results["Unmatched nonblank crash IDs"] = int((v["crash_record_id"].ne("") & v["crash_link"].isna()).sum())
results["Different linked crash dates"] = int((v["crash_link"].notna() & (v["crash_date"].str[:10] != v["crash_link"].str[:10])).sum())
v["crash_link"] = v["crash_link"].notna()  # True means a matching crash record exists.
results.update(format_counts)

# Vehicle ID validity and composite-key uniqueness.
vid = v["vehicle_id"]
missing = vid.eq("")
invalid = ~vid.str.fullmatch(r"\d+") & ~missing
linked = v[~missing]
duplicates = linked.duplicated(subset=["crash_record_id", "vehicle_id"])
results["Invalid VEHICLE_ID"] = int(invalid.sum())
results["Duplicate crash-vehicle pairs"] = int(duplicates.sum())
missing_by_type = v.loc[missing, "unit_type"].value_counts()
missing_by_type.rename_axis("unit_type").reset_index(name="count").to_csv(
    out / "missing_vehicle_id_by_unit_type.csv", index=False)
print("\nMissing VEHICLE_ID by UNIT_TYPE:")
print(missing_by_type)

summary = pd.DataFrame(results.items(), columns=["Check", "Count"])
summary.to_csv(out / "quality_summary.csv", index=False)
print("\n", summary.to_string(index=False))
print("\nAssessment results saved to:", out)
print("Note: The original acquisition date filter excludes undated records.")
