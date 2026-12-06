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

# Clean formatting while retaining all input rows and identifiers.
for col in cols:
    v[col] = v[col].str.strip()
for col in ["crash_record_id", "unit_type", "vehicle_type"]:
    v[col] = v[col].str.upper()
c["crash_record_id"] = c["crash_record_id"].str.strip().str.upper()

unknown = {"UNKNOWN", "UNK", "UNABLE TO DETERMINE", "UNKNOWN/NA"}
not_applicable = {"NA", "N/A", "NOT APPLICABLE"}

# Retain the same derived fields as the original Vehicles script.
unit_ok = v["crash_unit_id"].str.fullmatch(r"\d+")
crash_ok = v["crash_record_id"].str.fullmatch(r"[A-F0-9]{128}")
v["date_parsed"] = pd.to_datetime(v["crash_date"], errors="coerce")
v["duplicate_unit"] = v["crash_unit_id"].ne("") & v["crash_unit_id"].duplicated(keep=False)
v["duplicate_pair"] = v["crash_unit_id"].ne("") & v.duplicated(["crash_record_id", "crash_unit_id"], keep=False)
crash_dates = c.drop_duplicates("crash_record_id").set_index("crash_record_id")["crash_date"]
v["crash_link"] = v["crash_record_id"].map(crash_dates).notna()

# 6. Do not guess missing vehicle types; separate cars and SUVs.
v["type_status"] = "REPORTED"
v.loc[v["vehicle_type"].eq(""), "type_status"] = "MISSING"
v.loc[v["vehicle_type"].isin(unknown), "type_status"] = "UNKNOWN"
v.loc[v["vehicle_type"].isin(not_applicable), "type_status"] = "NOT_APPLICABLE"
nonvehicle = v["unit_type"].isin({"PEDESTRIAN", "BICYCLE", "NON-MOTOR VEHICLE"})
v.loc[nonvehicle & v["vehicle_type"].isin({""} | not_applicable), "type_status"] = "NOT_APPLICABLE"
v["vehicle_group"] = "OTHER_OR_UNRESOLVED"
v.loc[v["vehicle_type"].eq("PASSENGER"), "vehicle_group"] = "PASSENGER_CAR"
v.loc[v["vehicle_type"].isin({"SUV", "SPORT UTILITY VEHICLE (SUV)"}), "vehicle_group"] = "SUV"

# Save all rows and the separate passenger-car/SUV comparison file.
v.to_csv(out / "vehicles_2024_cleaned.csv", index=False)
valid = (v["vehicle_group"].isin(["PASSENGER_CAR", "SUV"]) & unit_ok & crash_ok
         & ~v["duplicate_unit"] & v["crash_link"] & v["date_parsed"].dt.year.eq(year))
v.loc[valid].to_csv(out / "cars_vs_suvs_2024.csv", index=False)

# Reload both exported CSVs and validate the saved records and values.
full = pd.read_csv(out / "vehicles_2024_cleaned.csv", dtype=str, keep_default_na=False)
comparison = pd.read_csv(out / "cars_vs_suvs_2024.csv", dtype=str, keep_default_na=False)
keys = ["crash_unit_id", "crash_record_id", "vehicle_id"]
nonblank = full["vehicle_id"].ne("")
checks = {
    "Full row count preserved": len(full) == len(v),
    "Full column names preserved": list(full.columns) == list(v.columns),
    "Identifiers preserved": full[keys].equals(v[keys].reset_index(drop=True)),
    "Vehicle groups preserved": full["vehicle_group"].equals(v["vehicle_group"].reset_index(drop=True)),
    "Type status preserved": full["type_status"].equals(v["type_status"].reset_index(drop=True)),
    "No invalid nonblank vehicle IDs": full.loc[nonblank, "vehicle_id"].str.fullmatch(r"\d+").all(),
    "No duplicate nonblank crash-vehicle keys": not full.loc[nonblank].duplicated(["crash_record_id", "vehicle_id"]).any(),
    "Comparison row count correct": len(comparison) == int(valid.sum()),
    "Comparison identifiers preserved": comparison[keys].equals(v.loc[valid, keys].reset_index(drop=True)),
    "Comparison vehicle groups preserved": comparison["vehicle_group"].equals(v.loc[valid, "vehicle_group"].reset_index(drop=True)),
}
validation = pd.DataFrame(checks.items(), columns=["Check", "Passed"])
validation.to_csv(out / "vehicles_cleaning_validation.csv", index=False)

results = {"Cleaned Vehicles records": len(full),
           "Comparison records": len(comparison),
           "Missing VEHICLE_ID": int((~nonblank).sum())}
results.update({f"Vehicle group: {x}": int(n) for x, n in full["vehicle_group"].value_counts().items()})
results.update({f"Type status: {x}": int(n) for x, n in full["type_status"].value_counts().items()})
summary = pd.DataFrame(results.items(), columns=["Check", "Count"])
summary.to_csv(out / "vehicles_cleaning_summary.csv", index=False)
print("\n", summary.to_string(index=False))
print("\n", validation.to_string(index=False))
if not all(checks.values()):
    raise ValueError("Vehicles export validation failed. See vehicles_cleaning_validation.csv.")
print("\nAll Vehicles export validation checks passed.")
