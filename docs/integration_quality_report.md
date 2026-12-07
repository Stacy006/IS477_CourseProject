# Data Integration and Post-Integration Quality Assessment

**Responsible member:** Netsh Sasikumar  
**Run date:** December 6, 2026; crash dates in 2024  
**Scripts:** [integrate_data.py](../integrate_data.py) (joins), [assess_integration.py](../assess_integration.py) (post-integration checks)

## 1. Inputs and joins

| Input | Rows | File |
|---|---:|---|
| Cleaned People | 246,702 | `data/processed/people_2024_clean.csv` |
| Cleaned Crashes | 112,056 | `data/processed/crashes_2024_clean.csv` |
| Cleaned Vehicles (Allen) | 228,316 | `data/processed/vehicles_2024_cleaned.csv` |

The raw files come from the team's Box links with `download_data.py` (no API calls).
Allen's `clean_vehicles.py` builds the cleaned Vehicles file from the same raw files.
Row counts match the status report.

Raw file SHA-256 values (from `download_data.py` and [timeliness.csv](../results/integration/timeliness.csv)):

| File | SHA-256 |
|---|---|
| `crashes_2024.csv` | `433bfe788082d50b0ba664c097500e441b800cf7d178ca02dcbd887ef3ec4ed8` |
| `vehicles_2024.csv` | `3e68baa2478f88851b465a38b5c1062351ab5a7990dabe08b7c29d0d032be6e7` |
| `people_2024.csv` | `5c740ce9afcd95d4b3658567d13e0eed79fcda2fcc5afba5fd7deac03dd0c637` |

The Box files are not byte-identical to the earlier API pull of November 15, 2026. Same
rows and columns, but one crash was updated at the source: its two units and two people
have new `crash_unit_id` and `person_id` values, and two crash fields changed. No count,
link, or check result changed. Only the SHA-256 values in `summary.csv` changed.

Joins, as in the Project Plan:

1. People → Crashes on `crash_record_id`, left join.
2. People → Vehicles on `crash_record_id + vehicle_id`, left join.
   Only Vehicles rows with a `vehicle_id` enter this join.

Before each join, the script checks that the Crashes key and the Vehicles key are
unique (`duplicated()`), so each person matches at most one crash and one vehicle.
After each join, it checks that the row count is unchanged. `merge(..., indicator=True)`
records which People rows found a match.

IDs are trimmed and uppercased on all sides first. Raw Crashes and Vehicles crash
IDs are lowercase (112,056 and 228,316 rows); cleaned People and Allen's cleaned
Vehicles IDs are already uppercase. Without this step, Crashes would match nothing.

**Vehicles input:** Allen's first cleaned file dropped `vehicle_id`, so integration
originally read raw Vehicles and copied his type rule. Allen updated
his Vehicles scripts to keep `vehicle_id`, and `integrate_data.py` now joins his
cleaned file directly, using his `vehicle_group` (PASSENGER_CAR, SUV, or
OTHER_OR_UNRESOLVED; types are never guessed). His file has `vehicle_id` for 222,161
of 228,316 units; the 6,155 blanks match the raw file, all IDs are digits, and every
`vehicle_id` equals the raw value for the same `crash_unit_id`. All counts below
match the earlier raw-Vehicles run and the earlier API run.

**Output:** `data/integrated/people_crashes_vehicles_2024.csv`, 246,702 rows and
72 columns: all cleaned People columns, selected Crashes fields (`crashes_*`),
selected Vehicles fields including original `vehicles_vehicle_type` and standardized
`vehicles_vehicle_group` (`vehicles_*`), and three status fields:
`crash_link_status`, `vehicle_link_status`, and `rq2_vehicle_group`.

## 2. Post-integration assessment

### Consistency

| Check | Result |
|---|---:|
| Rows: People in / after Crashes join / after Vehicles join | 246,702 / 246,702 / 246,702 |
| Duplicate `person_id` (People and output) | 0 |
| Duplicate `crash_record_id` in Crashes | 0 |
| Duplicate `crash_unit_id` in Vehicles | 0 |
| Duplicate non-blank `crash_record_id + vehicle_id` in Vehicles | 0 |
| Vehicles rows with blank `vehicle_id` (left out of join) | 6,155 |
| Unusual ID formats (person, crash, vehicle, unit IDs) | 0 |

No row multiplication occurred. See [id_uniqueness.csv](../results/integration/id_uniqueness.csv)
and [id_formats.csv](../results/integration/id_formats.csv).

### Completeness

All 246,702 People rows matched Crashes. Vehicle links by person type:

| Person type | Matched | No `vehicle_id` (expected) | No `vehicle_id` (unexpected) | Has `vehicle_id`, unmatched |
|---|---:|---:|---:|---:|
| Driver | 191,039 | – | 37 | 0 |
| Passenger | 49,659 | – | 0 | 0 |
| Pedestrian | – | 3,345 | – | 0 |
| Bicycle | – | 2,349 | – | 0 |
| Non-motor vehicle | – | 246 | – | 0 |
| Non-contact vehicle | 18 | – | 9 | 0 |
| **Total** | **240,716** | **5,940** | **46** | **0** |

Pedestrians, cyclists, and non-motor-vehicle people have no vehicle unit, so their
missing links are expected. The 37 drivers and 9 non-contact-vehicle records lack
`vehicle_id` in the source; they are kept and labeled, not dropped. No People record
with a `vehicle_id` failed to match. 240,698 of 240,735 drivers and passengers
(99.98%) linked to a vehicle.

In the other direction, 28,363 Vehicles units have no People record: 27,299 parked,
1,032 driverless, and 32 disabled vehicles. These units have no occupant, so this is
expected. 249 crashes have no People records; these are the same 249 crashes with
missing `injuries_total`.

Missing values in key output fields: `injury_classification` 39 (0.016%),
`vehicle_id` 5,986 (2.43%), all other ID/date fields 0. Among linked rows,
vehicle type is `UNKNOWN/NA` for 17,298 and unit type is blank for 1. See
[link_status_by_person_type.csv](../results/integration/link_status_by_person_type.csv)
and [missing_key_fields.csv](../results/integration/missing_key_fields.csv).

### Accuracy

**Linked dates:** People crash dates equal Crashes dates for all 246,702 rows and
Vehicles dates for all 240,716 linked rows (100% agreement).

**Injury totals:** People injury classifications were counted per crash and
compared with the Crashes summary fields.

| Crashes field | People category | Crashes compared | Agree |
|---|---|---:|---:|
| `injuries_fatal` | FATAL | 111,807 | 111,807 |
| `injuries_incapacitating` | INCAPACITATING | 111,807 | 111,807 |
| `injuries_non_incapacitating` | NONINCAPACITATING | 111,807 | 111,807 |
| `injuries_reported_not_evident` | REPORTED_NOT_EVIDENT | 111,807 | 111,807 |
| `injuries_total` | sum of the four above | 111,807 | 111,807 |
| `injuries_no_indication` | NO_INJURY | 111,807 | 111,807 |

Agreement is 100%; [injury_discrepancies.csv](../results/integration/injury_discrepancies.csv)
is empty. The 249 crashes with no People records and blank injury counts could not
be compared. Agreement shows the datasets are consistent with each other; it does
not verify real-world injuries.

### Timeliness

All crash dates in all three inputs fall in 2024 (January 1 00:00 to December 31
23:47); none are invalid. The files do not record when they were downloaded or when
the portal last updated them, so this check uses crash dates and SHA-256 values. The Box files are fixed copies, so a later download gives the same values. The
live portal may change after these copies were made. In this snapshot, no link or
injury count disagreed between the three files. See
[timeliness.csv](../results/integration/timeliness.csv) and
[monthly_counts.csv](../results/integration/monthly_counts.csv).

## 3. Records available for RQ2

Drivers and passengers linked to a vehicle, by vehicle group:

| Group | Drivers | Passengers | Total | Known injury classification |
|---|---:|---:|---:|---:|
| Passenger car | 115,903 | 31,107 | 147,010 | 146,987 |
| SUV | 30,355 | 9,738 | 40,093 | 40,091 |
| Excluded: other reported type | | | 36,299 | |
| Excluded: unknown type | | | 17,296 | |
| Excluded: no vehicle link | 37 | 0 | 37 | |

These are eligibility counts, not analysis results. Filter on
`rq2_vehicle_group` in {PASSENGER_CAR, SUV}. See
[rq2_vehicle_group_counts.csv](../results/integration/rq2_vehicle_group_counts.csv).

## 4. Validation

All eight checks in [validation.csv](../results/integration/validation.csv) passed:
People rows preserved, no row multiplication, unique `person_id`, all People
matched Crashes, no People with `vehicle_id` unmatched, linked dates agree, injury
counts agree, and Allen's `vehicle_id` values match raw Vehicles. `integrate_data.py` also stops
with an error if a join key repeats in Crashes or Vehicles, or if a join changes the
number of People rows.

## 5. Reproducing this stage

Tested on December 6, 2026 with Python 3.13.5 and pandas 3.0.6.
Run from the repository root, in this order:

```bash
python -m pip install -r requirements.txt
python download_data.py
python clean_crashes.py
python clean_people.py
python clean_vehicles.py
python integrate_data.py
python assess_integration.py
```

Or run `python run_all.py --skip-download --curation-only` after `download_data.py`.
`clean_vehicles.py` must run before integration; it creates the cleaned Vehicles file. No script in this stage calls the portal API; the only
download is `download_data.py` (Box). Outputs:

- `data/integrated/people_crashes_vehicles_2024.csv`: integrated data (162 MB; not committed).
- [`results/integration/`](../results/integration): assessment tables, [validation.csv](../results/integration/validation.csv),
  and [summary.csv](../results/integration/summary.csv) with key counts and SHA-256 hashes.

Read ID columns as strings and `injured` as pandas' nullable `boolean`.

## 6. Limitations and next steps

- The integrated file exceeds 50 MB and needs the team's shared Box link.
- 46 People records lack a `vehicle_id` the source never provided; they cannot be linked.
- Results describe the Box snapshot; later source updates may change counts.
