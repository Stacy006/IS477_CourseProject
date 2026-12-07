# Chicago Traffic Crashes in 2024

## Contributors

- Stacy Yang
- Zijian Chen
- Allen Wang
- Netsh Sasikumar Lathaasri

### Individual Contributions

- **Stacy Yang:** Data acquisition, SHA-256 integrity verification, raw data preservation and automated retrieval, Crashes data quality assessment and cleaning, data dictionary development, and machine-readable metadata creation.

- **Zijian Chen:** Assessed and cleaned the People data, documented its derived fields and linkage checks, and validated injury mappings and record preservation. Completed both person-level comparisons, generated the aggregate tables and figures, and integrated the findings, limitations and reproduction instructions into this report.

- **Allen Wang:** Conducted Vehicles data quality assessment and cleaning, standardized identifiers and vehicle classifications, implemented post-cleaning validation, developed the automated run-all workflow, documented software dependencies, and prepared data reuse and software licensing documentation. Tested the data curation workflow from integrity verification through post-integration quality assessment.

- **Netsh Sasikumar Lathaasri:** Integrated the cleaned Crashes, Vehicles, and People datasets with [integrate_data.py](integrate_data.py), documented the dataset relationships and join keys, and built the post-integration quality checks in [assess_integration.py](assess_integration.py). Wrote the [Integration Quality Report](docs/integration_quality_report.md), found and helped resolve the missing `vehicle_id` problem in the cleaned Vehicles file, and updated the integration scripts to use the preserved Box datasets instead of the API.

## Summary

In 2024, Chicago police recorded 112,056 traffic crashes. A crash report can tell us that someone was hurt, but answering who was hurt requires the individual records. A crash involving a driver, a passenger and a pedestrian contributes one event to the Crashes table and three observations to a person-level comparison. We used that distinction to ask two questions. How did injury proportions and severity differ among pedestrians, cyclists, drivers and passengers in recorded crashes? Among drivers and passengers who could be linked to a passenger car or an SUV, how did the proportion injured differ by vehicle group?

We used three City of Chicago datasets covering January through December 2024. Crashes provides event identifiers, dates and injury totals. Vehicles describes 228,316 units involved in those events, including their unit and vehicle types. People records the roles and reported injuries of 246,702 individuals. We used fixed copies of all three inputs so that changes to the city's historical records would not alter the population midway through the comparison. The workflow downloads those copies, checks the data, standardizes identifiers and joins each person to the corresponding crash and, where possible, vehicle.

We kept everyone in the integrated table and decided eligibility separately for each question. A pedestrian with no vehicle identifier still belongs in the pedestrian comparison. A driver without a vehicle link contributes to the driver results but cannot be assigned to a car or an SUV. The same principle applies to outcome information. A recorded classification of no indication of injury supplies a known outcome. A blank classification leaves the outcome unresolved. Each injury proportion uses people with a known classification as its denominator. For severity, the denominator changes to people already classified as injured within that group.

Pedestrians had the highest proportion injured: 2,935 of 3,345, or 87.74%. Cyclists followed at 71.52%, passengers at 14.07% and drivers at 7.32%. Counts tell a different part of the story. Drivers accounted for 13,994 injured people, the largest count of the four groups, because they made up most of the records. Among injured pedestrians, 451 were classified as having an incapacitating injury and 34 as fatally injured. Together those categories accounted for 16.52% of injured pedestrians. The percentages for injured cyclists, drivers and passengers were 10.60%, 6.72% and 6.24%, respectively.

The vehicle comparison included 146,987 passenger-car occupants and 40,091 SUV occupants with known outcomes. Injuries were recorded for 10.01% and 8.54%, respectively, a difference of 1.46 percentage points calculated before rounding. The data describe people already involved in police-recorded crashes. They provide neither travel exposure nor a controlled comparison of otherwise similar collisions. Differences in traffic conditions, the mix of occupants, reporting practices or circumstances of impact could affect these percentages.

The accompanying tables preserve group sizes, unknown outcomes and exclusions alongside the plotted percentages. This makes it possible to trace a reported number back to the people who qualified for that calculation. The [analysis script](analyze_data.py) and [aggregate results](results/analysis) can also be used to reproduce each figure from the preserved inputs. A second count using the original People and Vehicles files reproduced the group totals, injury counts and all sixteen severity cells.

## Data Profile

<!-- Maximum 2,000 words. -->

### Data Sources and Dataset Structure

This project uses three publicly available datasets published by the City of Chicago through the Chicago Data Portal: Traffic Crashes - Crashes, Traffic Crashes - Vehicles, and Traffic Crashes - People. The project focuses on records from January 1 to December 31, 2024.

The three datasets describe traffic crashes at different levels of observation.

| Dataset | Unit of Observation | Records | Variables |
| --- | --- | ---: | ---: |
| Crashes | Individual traffic crash | 112,056 | 49 |
| Vehicles | Individual unit involved in a crash | 228,316 | 71 |
| People | Individual person involved in a crash | 246,702 | 29 |

#### Crashes Dataset

The [Crashes dataset](https://data.cityofchicago.org/d/85ca-t3if) contains crash-level information, including crash dates, roadway conditions, weather conditions, contributing factors, geographic locations, and reported injury counts. Each crash is identified by `crash_record_id`.

This dataset provides the crash-level context for both research questions and serves as the reference table for linking records across the three datasets.

#### Vehicles Dataset

The [Vehicles dataset](https://data.cityofchicago.org/d/68nd-jvt3) contains information about individual units involved in traffic crashes, including unit types, vehicle types, vehicle characteristics, and driving maneuvers. Each unit is identified by `crash_unit_id`.

The `vehicle_type` variable is particularly relevant to the second research question because it supports the classification of passenger cars and SUVs.

#### People Dataset

The [People dataset](https://data.cityofchicago.org/d/u6pd-qa9d) contains person-level information, including road user types, demographic characteristics, safety equipment, and reported injury classifications. Each person record is identified by `person_id`.

The `person_type` and `injury_classification` variables are central to the first research question, while vehicle linkage information supports the comparison of injury proportions among passenger-car and SUV occupants in the second research question.

Together, these datasets support a person-level analysis that incorporates both crash-level context and vehicle-level characteristics.

### Data Acquisition and Integrity Verification

The three datasets were originally acquired from the Chicago Data Portal using the Socrata API. The [acquire_data.py](acquire_data.py) script retrieves records for the 2024 calendar year and saves them as CSV files.

Because the Chicago Data Portal datasets are continuously updated, retrieving data directly from the API at different times may produce different results. To improve reproducibility, the project preserves fixed copies of the three raw datasets rather than relying exclusively on live API requests.

The preserved datasets are available in the [Box shared folder](https://uofi.box.com/s/um4f1xj6sn85lqd67gpy63hrfddvdmsm). The [download_data.py](download_data.py) script automates the retrieval of these files and saves them to the `data/raw/` directory.

The downloader checks each file against the SHA-256 digest of the Box snapshot used for the final analysis. It replaces the local CSV only after verification succeeds. The [input checks](check_crashes.py) also verify all three digests when reusing previously downloaded files.

This approach distinguishes data acquisition from data retrieval: the original acquisition script documents how the data were collected from the source, while the download script allows future users to retrieve the same preserved data snapshots for reproducible analysis.

### Data Storage and Organization

The project uses a structured directory organization to separate raw data, processed data, integrated data, analytical results, and documentation.

Because each of the three raw CSV files exceeds 50 MB, the original datasets are stored externally in a [Box shared folder](https://uofi.box.com/s/um4f1xj6sn85lqd67gpy63hrfddvdmsm) rather than directly in the GitHub repository.

The following directories organize the project data and supporting materials:

| Directory | Purpose |
| --- | --- |
| `data/raw/` | Preserved original CSV datasets retrieved from Box. |
| `data/processed/` | Cleaned datasets and intermediate processing outputs. |
| `data/integrated/` | Integrated datasets generated by combining the three data sources. |
| `results/` | Data quality assessment results and analytical outputs. |
| `docs/` | Data documentation, quality reports, data dictionary, and machine-readable metadata. |

The three raw datasets are stored locally at the following paths after running `download_data.py`:

- `data/raw/crashes_2024.csv`
- `data/raw/vehicles_2024.csv`
- `data/raw/people_2024.csv`

Raw data are kept separate from processed and integrated outputs to preserve the original records and maintain transparency throughout the data curation process. This organization also supports reproducibility by establishing consistent locations for workflow inputs and outputs.

### Data Lifecycle

The [project plan](ProjectPlan.md) defined two questions and their denominators before analysis. The team acquired the 2024 records, preserved fixed input files in Box and separated raw data from generated files. Source-specific checks and cleaning preceded the person-level joins. After validating those joins, the [analysis](analyze_data.py) produced aggregate results and figures. The repository pairs these outputs with versioned code, a dictionary and metadata so that a reader can reproduce a published result from its inputs.

### Data Integration and Dataset Relationships

The three datasets describe the same crashes at three levels. One crash can have many vehicles and many people, and one vehicle can have many people.

| Dataset | One row is | Key used |
| --- | --- | --- |
| Crashes | One crash | `crash_record_id` |
| Vehicles | One unit in a crash | `crash_unit_id`; `crash_record_id` + `vehicle_id` |
| People | One person in a crash | `person_id`; `crash_record_id`; `crash_record_id` + `vehicle_id` |

The [integrate_data.py](integrate_data.py) script uses cleaned People as the base table, so the integrated dataset has one row per person. It adds columns from the other two datasets with two left joins:

1. People to Crashes on `crash_record_id`.
2. People to Vehicles on `crash_record_id` + `vehicle_id`. Only Vehicles rows that have a `vehicle_id` are used in this join.

Before joining, the script trims and uppercases all IDs. The raw Crashes and Vehicles files use lowercase `crash_record_id` values, while the cleaned People file uses uppercase, so without this step no Crashes records would match. The script also stops with an error if a join key repeats in Crashes or Vehicles, or if a join changes the number of People rows.

The Vehicles `crash_unit_id` is not used to link people to vehicles. The People `vehicle_id` matches the Vehicles `vehicle_id` within the same crash. See the [Data Dictionary](docs/data_dictionary.md) for the metadata discrepancy.

The integrated file is `data/integrated/people_crashes_vehicles_2024.csv`. It has 246,702 rows and 72 columns: all cleaned People columns, 13 Crashes columns, 7 Vehicles columns, and three status columns. `crash_link_status` and `vehicle_link_status` show whether each person matched, and `rq2_vehicle_group` marks each driver and passenger as passenger car, SUV, or excluded. The file is 162 MB, so it is not stored in GitHub.

Allen's initial cleaned Vehicles file did not retain `vehicle_id`, preventing the linkage between People and Vehicles. The team resolved this issue by updating the Vehicles cleaning scripts to retain `vehicle_id` and modifying `integrate_data.py` to use the revised cleaned file. An additional validation check confirmed that each `vehicle_id` matched its raw value for the same `crash_unit_id`. All integration results remained unchanged.

Crash and vehicle values repeat for every person in the same crash or vehicle. Count crashes and vehicles from the Crashes and Vehicles datasets, not from the integrated file.

### Ethical and Legal Considerations
All three datasets are publicly available through the Chicago Data Portal and are subject to the City of Chicago's Data Terms of Use. The original data sources are properly cited, and their applicable reuse terms are documented in [DATA_LICENSE.md](DATA_LICENSE.md).

The project uses the datasets for educational and research purposes. Original data are preserved separately from cleaned and integrated datasets to maintain transparency and prevent unintended modifications to source records.

Although the datasets are publicly available, the project respects individual privacy by focusing on aggregated injury patterns rather than attempting to identify individuals involved in traffic crashes.

The software developed by the project team is released under the [MIT License](LICENSE). This license does not apply to the original City of Chicago datasets.

### Metadata and Data Documentation

To improve data interpretability and transparency, the project provides both human-readable documentation and machine-readable metadata.

The [Data Dictionary](docs/data_dictionary.md) documents all 149 original variables across the three raw datasets, including variable names, official data types, and available field descriptions. It also describes derived variables generated during data cleaning and integration, dataset relationships, and join keys. Variables without official descriptions are explicitly identified to avoid introducing unsupported definitions.

The [Machine-readable Metadata](docs/metadata.jsonld) follows the Schema.org Dataset vocabulary and uses the JSON-LD format. It describes the project title, research scope, contributors, temporal and geographic coverage, original data sources, download locations, and related documentation.

Together, these resources support data discovery, interpretation, reuse, and reproducibility by providing documentation for both human users and automated systems.

## Data Quality

<!-- 500–1,000 words in total. Cover accuracy, completeness, timeliness, and consistency. -->

### Pre-integration Data Quality Assessment

#### Crashes Dataset

The Crashes dataset was assessed across four data quality dimensions using [assess_crashes.py](assess_crashes.py).

- **Completeness:** Several work-zone-related variables had missing rates exceeding 99%, partly because these fields are not applicable to every crash. The `injuries_total` variable was missing in 249 records (0.22%), while latitude and longitude were each missing in 1,189 records (1.06%).

- **Accuracy:** The assessment identified 194 records with a posted speed limit of zero and two crashes involving unusually large numbers of traffic units (16 and 18). These values were identified as potential quality concerns rather than confirmed errors because their accuracy could not be independently verified.

- **Consistency:** No duplicate crash identifiers or mismatches in injury totals were identified. However, three records were classified as `NO INJURY / DRIVE AWAY` despite reporting positive injury counts, indicating potential inconsistencies between crash classifications and injury information.

- **Timeliness:** Police notification occurred more than 24 hours after the crash in 10,528 records (9.40%). These delays may affect the timeliness of recorded crash information but do not necessarily indicate inaccurate records.

Overall, the assessment identified several limitations without establishing sufficient evidence to justify deleting records or replacing uncertain values.

Detailed assessment procedures and results are available in the [Crashes Data Quality Report](docs/crashes_quality_report.md).

#### Vehicles Dataset
The Vehicles dataset contains 228,316 records and was assessed
using [vehicle_assessment.py](vehicle_assessment.py) across
four data quality dimensions.

- **Completeness:** A total of 6,155 records (2.70%) had missing vehicle IDs and vehicle types, while 162 records (0.07%) had missing unit types. Additionally, 17,186 records (7.53%) had vehicle types classified as UNKNOWN. Most missing vehicle IDs were associated with pedestrians, bicycles, and non-motor vehicles, suggesting that many missing values were structurally appropriate.
- **Accuracy:** Identifier format checks identified no invalid nonblank vehicle IDs, invalid crash unit IDs, or unusual crash record IDs. However, these checks establish format validity rather than independently verifying the accuracy of the original reported information.

- **Consistency:** No duplicate crash unit IDs, duplicate nonblank crash-vehicle key combinations, unmatched crash identifiers, or conflicting linked crash dates were identified. Capitalization differences in all 228,316 crash record IDs were identified for normalization before integration.

- **Timeliness:** All retrieved records contained valid crash dates within the 2024 calendar year. However, the original acquisition filter excluded records without valid crash dates. Preserved data snapshots were used to maintain consistency across repeated executions.

Overall, the assessment supports integration with the Crashes and People datasets while identifying missing and unknown vehicle classifications as limitations for vehicle comparisons.

Detailed assessment procedures and results are available in the
[Vehicles Data Quality Report](vehicles_data_quality_report.md).

#### People Dataset

The [People assessment](assess_people.py) checked the categories and identifier formats used to construct the comparison groups. All nonblank person types and injury classifications belonged to recognized categories. This supports consistent coding; police classifications alone cannot establish the accuracy of a medical outcome. For completeness, 39 of 246,702 people lacked an injury classification. Vehicle IDs were missing for 5,986 people, including all 3,345 pedestrians and all 2,349 cyclists. Among drivers and passengers, 37 drivers and zero passengers lacked a vehicle ID. A missing vehicle link therefore has different consequences for the two research questions.

For consistency, person IDs were unique, every person matched a crash and all 240,716 people with a vehicle ID matched a vehicle on the composite key. Linked timestamps agreed. For timeliness, all retained crash dates could be parsed and fell within 2024. This check describes coverage of the dated extract. It cannot measure how promptly a police report was entered or how many undated records an upstream date filter excluded. [People quality report](docs/people_quality_report.md) · [Linkage by person type](results/people/vehicle_links_by_person_type.csv)

### Post-integration Data Quality Assessment

The [assess_integration.py](assess_integration.py) script checks the integrated dataset on the four quality dimensions. All eight validation checks in [validation.csv](results/integration/validation.csv) passed. Full tables are in [results/integration/](results/integration) and the [Integration Quality Report](docs/integration_quality_report.md).

- **Consistency:** All 246,702 People records are kept, with no duplicate `person_id` and no extra rows from the joins. There are no duplicate keys in Crashes or Vehicles. Crash dates in People match Crashes for all records and match Vehicles for all 240,716 linked records.

- **Completeness:** All People records matched a crash. Of 246,702 people, 240,716 linked to a vehicle. Another 5,940 have no `vehicle_id` as expected, because they are pedestrians, cyclists, or non-motor-vehicle users. The remaining 46 (37 drivers and 9 non-contact-vehicle records) have no `vehicle_id` in the source data. They are kept and labeled `NO_VEHICLE_ID_UNEXPECTED`. No person with a `vehicle_id` failed to match. In the other direction, 28,363 vehicle units have no person record (parked, driverless, or disabled vehicles), and 249 crashes have no People records.

- **Accuracy:** Injury counts from People match the Crashes injury fields for all 111,807 crashes that have injury data, in every injury category. This shows the datasets agree with each other. It does not prove the injuries were recorded correctly.
- **Timeliness:** All crash dates in the three datasets are in 2024. The raw files do not store a download date or a portal update date, so this check uses crash dates and SHA-256 values. The Box files are fixed copies, so repeated downloads give the same data, but the live portal may have changed since.

For Research Question 2, 147,010 drivers and passengers are in passenger cars and 40,093 are in SUVs. Another 53,595 are excluded because their vehicle type is another type or unknown, and 37 drivers are excluded because they have no vehicle link. These are eligibility counts, not analysis results.

The Box files differ slightly from our first API download. Compared with the earlier extract, one crash, its two units and two people have different identifiers in the Box snapshot. No counts or check results changed.

## Data Cleaning

<!-- Maximum 1,000 words in total. Connect cleaning operations to identified quality issues. -->

### Crashes Dataset

The [clean_crashes.py](clean_crashes.py) script addresses the consistency and timeliness issues identified during the Crashes data quality assessment. Rather than deleting potentially problematic records or modifying uncertain source values, the script adds three derived variables:

- `injury_type_conflict`: Flags records classified as `NO INJURY / DRIVE AWAY` that contain positive injury counts.
- `notification_delay_hours`: Calculates the difference between the crash timestamp and the police notification timestamp in hours.
- `late_notification`: Flags records for which police notification occurred more than 24 hours after the crash.

These operations make potential data quality issues explicit while preserving the original information. Missing values and unusual observations are retained because there is insufficient evidence to determine appropriate replacements.

The cleaned dataset is saved as `data/processed/crashes_2024_clean.csv`. All 112,056 original records are retained, and the number of variables increases from 49 to 52.

The script also reloads the cleaned dataset to check its row count, column count, duplicate crash identifiers, injury conflicts, and late notification counts. Definitions of the derived variables are provided in the [Data Dictionary](docs/data_dictionary.md).

### Vehicles Dataset
The Vehicles dataset was cleaned using [clean_vehicles.py](clean_vehicles.py) to address identified quality issues.

- **Formatting:** Standardized whitespace and converted crash record IDs to uppercase for consistent integration.
- **Missing values:** Distinguished missing, unknown, and non-applicable vehicle types without imputing values.
- **Classification:** Grouped vehicles into PASSENGER_CAR, SUV, and OTHER_OR_UNRESOLVED.
- **Identifiers:** Retained vehicle IDs and crash unit IDs to support dataset linkage.

All 228,316 records were preserved, including 136,486 passenger cars, 35,781 SUVs, and 56,049 other or unresolved units. A separate comparison dataset contains 172,267 passenger cars and SUVs.

All ten post-cleaning validation checks passed, confirming record preservation, classification consistency, and identifier integrity.

See the [Vehicles Data Quality Report](vehicles_data_quality_report.md) for detailed methods and results.

### People Dataset

The [People cleaning script](clean_people.py) preserved all 246,702 rows and the 29 original columns. It standardized identifier case and surrounding whitespace to support exact joins and converted valid timestamps to a consistent representation. Five analysis fields and fifteen review flags brought the cleaned file to 49 columns. The flags retain ambiguous observations for review. For example, an absent vehicle link cannot disqualify a pedestrian from the road-user analysis.

The script maps four person types to the comparison groups and retains other types separately. Fatal, incapacitating, nonincapacitating and reported-but-not-evident injuries map to `injured=True`. Only an explicit `NO INDICATION OF INJURY` maps to false. A missing or unresolved classification leaves both injury status and severity blank. This preserves the difference between 39 missing outcomes and 220,957 recorded without an indication of injury. Seven saved checks verify row preservation, CSV round trips, identifier order and nullable injury fields. [Validation](results/people/validation.csv) · [Field changes](results/people/changed_fields.csv) · [Data dictionary](docs/data_dictionary.md)

## Findings

### Research Question 1

How do injury proportions and injury severity distributions differ among pedestrians, cyclists, drivers and passengers in recorded Chicago crashes in 2024?

| Road user | All people | Known injury status | Injured | Missing or unknown | Injured / known |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pedestrians | 3,345 | 3,345 | 2,935 | 0 | 87.74% |
| Cyclists | 2,349 | 2,349 | 1,680 | 0 | 71.52% |
| Drivers | 191,076 | 191,076 | 13,994 | 0 | 7.32% |
| Passengers | 49,659 | 49,625 | 6,982 | 34 | 14.07% |

Pedestrians had the highest injury proportion and drivers the lowest. Nearly nine in ten recorded pedestrians had a reported injury, compared with approximately one in fourteen drivers. Drivers nevertheless accounted for the largest number of injured people. They were also the largest group in the file, with more than 57 times as many records as pedestrians. Comparing both counts and proportions matters here: the group with the greatest number of recorded injuries and the group with the highest share injured answer different questions. The four groups cover 246,429 people. Another 273 people had other road-user classifications and remain in the integrated dataset. [Group counts and denominators](results/analysis/road_user_injury.csv) · [Cohort accounting](results/analysis/cohort_counts.csv)

![Bar chart of injury proportions among four road-user groups, with pedestrians highest at 87.74 percent.](results/analysis/road_user_injury.png)

The severity comparison considers only injured people. Nonincapacitating injury was the most frequent classification in all four groups. Its share ranged from 48.51% of injured passengers to 68.21% of injured cyclists. Among injured pedestrians, 451 of 2,935 had an incapacitating injury and 34 had a fatal injury. Those two categories together represented 16.52% for pedestrians, compared with 10.60% for cyclists, 6.72% for drivers and 6.24% for passengers. Only three cyclist records carried a fatal classification, so small differences in that count would noticeably affect its percentage. The “reported, not evident” category made up 41.67% of injured drivers and 45.24% of injured passengers, compared with about 22% of injured pedestrians and 21% of injured cyclists. These are the classifications recorded in police reports; no clinical follow-up is available in this analysis. [Severity counts and percentages](results/analysis/road_user_severity.csv)

![Stacked bars showing the four injury severity categories within each group of injured people.](results/analysis/road_user_severity.png)

### Research Question 2

Among drivers and passengers, how do injury proportions differ between passenger-car and SUV occupants?

| Linked occupant group | All occupants | Known injury status | Injured | Missing or unknown | Injured / known |
| --- | ---: | ---: | ---: | ---: | ---: |
| Passenger car | 147,010 | 146,987 | 14,709 | 23 | 10.01% |
| SUV | 40,093 | 40,091 | 3,425 | 2 | 8.54% |

Using the unrounded proportions, the passenger-car group was higher by **1.46 percentage points**. The comparison starts with 240,735 drivers and passengers. Of these, 53,595 linked to another or unresolved vehicle type and 37 drivers had no vehicle link. Among the 187,103 occupants in the two named groups, 25 lacked a known injury outcome. Excluding those 25 only from the rate denominator leaves 187,078 occupants available for the comparison. Each occupant contributes one observation, including when several occupants were involved in the same crash. [Vehicle comparison](results/analysis/occupant_injury.csv) · [Exclusions](results/analysis/cohort_counts.csv)

![Bar chart comparing injury among occupants with known outcomes, 10.01 percent in passenger cars and 8.54 percent in SUVs.](results/analysis/occupant_injury.png)

The observed gap describes occupants of recorded crashes with usable vehicle and outcome information. The calculation pools drivers and passengers across different crash circumstances. Vehicle occupancy, impact conditions, speed and reporting may differ between groups. The files also lack the total number of trips made by each group during the year. These limits preclude interpreting the difference as a protective effect of an SUV or as an estimate of injury risk per trip.

## Future Work

The two comparisons suggest different follow-up questions. For pedestrians and cyclists, the largest observed contrast concerns whether an injury was recorded at all. For drivers and passengers in the two vehicle groups, the observed difference is much smaller. A useful next analysis would ask whether these patterns persist within comparable crash circumstances. The Crashes table includes fields for lighting, roadway conditions and time of occurrence. Before creating strata, we would check the number of people and the completeness of the outcome in each combination. Sparse groups would need counts alongside percentages, especially when interpreting fatal injuries.

A second extension would examine drivers and passengers separately within the vehicle comparison. The current analysis deliberately pools them because the question concerns occupants, but the first comparison shows that drivers and passengers have different injury proportions. If the two vehicle groups carry different mixes of drivers and passengers, their pooled proportions could differ even when people in the same role have similar outcomes. A follow-up could report the four role-by-vehicle combinations and then standardize both vehicle groups to the same distribution of roles. Publishing both the original and standardized proportions would show how much of the gap is associated with role composition.

Another question concerns the people left outside the two named vehicle groups. The largest exclusion comprises occupants linked to vehicles with another or unresolved type. These are distinct situations. A driver in a clearly identified truck falls outside the planned comparison by design. An occupant with an unknown vehicle type has insufficient information for assignment. A follow-up could separate the original vehicle labels, tabulate injury classifications within each exclusion reason and assess whether outcomes among unresolved records differ from those in the comparison. This would quantify how selection into the analytic sample shapes its interpretation without guessing a person's vehicle type.

Estimating injuries per trip, mile or hour of travel would require an additional source reporting exposure for the same population and period. The number of people in these crash records supplies none of those denominators. Before linking an exposure source, we would check its geographic boundaries, its definition of a trip and its ability to distinguish vehicle occupants from vehicles. For example, car trips alone cannot supply a denominator for passenger injuries unless there is also information about occupancy. We would document discrepancies in coverage before presenting a travel-based measure.

Finally, this project uses a fixed annual snapshot of records that the publisher can revise. Repeating the analysis for a later snapshot or another year would allow us to examine changes in record counts, classification coverage and vehicle linkage as well as changes in injury proportions. We would archive each input version and compare counts at each stage before interpreting any difference as a change in crash outcomes. If future work adds uncertainty intervals or adjusted comparisons, it should also account for people sharing a crash or vehicle. A sensitivity analysis that resamples entire crashes would retain this dependence. Publishing the group counts, eligibility rules and exact input versions together would let readers distinguish changes in the underlying records from changes introduced by the analytical choices.

## Challenges

One major challenge was maintaining reproducibility when working with continuously updated public datasets. Repeated API requests may return different records over time, making it difficult to reproduce the same analytical results. To address this issue, the team preserved fixed copies of the raw datasets in Box and developed an automated download script with SHA-256 verification. Separating acquisition, assessment, cleaning, integration, and analysis into individual scripts also improved workflow transparency and reproducibility.

Another challenge was distinguishing genuine data quality problems from missing or unusual values that may be valid in specific circumstances. For example, missing work-zone information may reflect non-applicability rather than incomplete reporting. Similarly, missing vehicle identifiers are expected for pedestrians and cyclists but require further attention for drivers. Instead of making unsupported corrections, the team retained the original values, distinguished missing and unknown categories, and introduced quality flags where appropriate.

Developing a comprehensive data dictionary required careful comparison between the raw CSV files and official source metadata. Fields without official descriptions were explicitly documented to avoid introducing unsupported interpretations. The discrepancy between the documented vehicle linkage and the identifiers observed in the actual datasets also required empirical verification of the join keys.

Maintaining consistent identifiers across datasets presented another integration challenge. The initial cleaned Vehicles file did not retain `vehicle_id`, and capitalization differences prevented exact matches between crash identifiers. The team resolved these issues by standardizing identifiers and retaining both vehicle and crash unit IDs during cleaning. After switching to the preserved Box snapshots, the integration workflow was rerun to confirm that the results remained unchanged.

Preserving the meaning of missing injury outcomes across CSV reads and writes was also important. A Boolean field needed to distinguish an explicit no-injury record from a person whose injury status was unknown. The cleaning script therefore uses a nullable Boolean field, which the analysis reads explicitly. Regression tests verify that these distinctions survive CSV round trips without incorrectly converting missing outcomes into uninjured observations.

Another challenge was determining which records could inform each research question. Removing everyone without a vehicle ID would exclude pedestrians and cyclists from the first comparison. Conversely, including occupants without usable vehicle classifications would undermine the second comparison. The team addressed this issue by preserving all person records during integration and applying question-specific eligibility rules during analysis. The cohort table documents these exclusions rather than silently removing observations.

Finally, the injury proportion and severity comparisons required different denominators. Injury proportions use people with known outcomes, whereas severity distributions use only people classified as injured within each group. Separate result tables and clearly labeled figures make these distinctions explicit. The team reconciled severity counts against injured group totals and independently checked the analytical results against the original People and Vehicles files. These checks reduced the possibility of incorrect joins, inconsistent classifications, or misleading percentages.

## Reproducing

### Software Requirements and Dependencies
The workflow was tested using Python 3.14 and the following packages:

- pandas (3.0.6)
- requests (2.34.2)
- Matplotlib (3.11.2)

Package versions are specified in [requirements.txt](requirements.txt).

From a fresh clone, open a terminal in the repository root and activate a new Python 3.14 virtual environment. Install the dependencies with `python -m pip install -r requirements.txt`.
### Data Retrieval
The original datasets are preserved in a [Box shared folder](https://uofi.box.com/s/um4f1xj6sn85lqd67gpy63hrfddvdmsm).

The [download_data.py](download_data.py) script automatically downloads the three datasets into `data/raw/` and verifies their SHA-256 checksums against the values recorded in the script.

Preserved snapshots ensure that repeated executions use consistent input data.
### Automated Workflow
The [run_all.py](run_all.py) script coordinates the complete workflow through separate Python scripts in the following order:

1. Data retrieval and integrity checks.
2. Pre-integration quality assessment.
3. Data cleaning.
4. Data integration.
5. Post-integration quality assessment.
6. Data analysis and visualization.

To execute the workflow, run `python run_all.py`. Allow network access to Box for the fixed CSVs. Once downloaded, those snapshots support all remaining stages offline. The analysis reads the locally generated `data/integrated/people_crashes_vehicles_2024.csv`.

To test data curation using existing raw snapshots, run `python run_all.py --skip-download --curation-only`. To regenerate the analytical tables and figures from an existing integrated file, run `python analyze_data.py`.

The full workflow was run in a fresh checkout with the final analysis added and a new Python 3.14.5 environment. All eleven stages completed, including Box retrieval, both joins, post-integration validation and figure generation. An independent tally against the Box People and Vehicles inputs reproduced the injury counts for all six comparison groups and the sixteen road-user severity counts.

The four processed-file hashes in the [integration summary](results/integration/summary.csv) correspond to CSVs with LF line endings. On Windows the generated CSVs used CRLF. Converting those line endings to LF reproduced all four reference hashes. The original Box downloads are verified byte for byte on every platform. If any of the eight integration checks fails, the workflow saves the diagnostic tables and stops before generating new analytical results.
### Expected Outputs
The data curation workflow generates the following outputs:

- Raw datasets in data/raw/.
- Cleaned datasets in data/processed/.
- Data quality and validation reports.
- An integrated dataset in data/integrated/ containing
  246,702 records and 72 columns.
- [Integration validation](results/integration/validation.csv) and [injury agreement](results/integration/injury_agreement.csv) in `results/integration/`.
- Four [aggregate tables and three PNG figures](results/analysis) regenerated by [analyze_data.py](analyze_data.py).

All ten Vehicles cleaning validation checks and all eight post-integration validation checks passed successfully.

### Final Reproducibility Verification

On December 6, 2026, the complete workflow was successfully reproduced from a fresh repository download on macOS using Python 3.13.15 and a newly created virtual environment.

- All dependencies were successfully installed from `requirements.txt`.
- All 11 workflow scripts completed successfully.
- All three raw dataset SHA-256 checksums matched the fixed Box snapshots.
- All 25 Boolean validation checks passed.
- All four cleaned and integrated dataset SHA-256 checksums matched the published reference values.
- The reproduced injury counts, proportions, and severity distributions matched the published analysis results.

The [People verification summary](results/people/verification_summary.json) documents an earlier validation conducted on November 15, 2026. Its environment, checksums, and workflow limitations reflect that earlier development stage rather than the final release. The final workflow was subsequently verified using the fixed Box snapshots as described above.

## References

### Datasets

- City of Chicago. (n.d.). *Traffic Crashes - Crashes* [Data set]. Chicago Data Portal. https://data.cityofchicago.org/d/85ca-t3if

- City of Chicago. (n.d.). *Traffic Crashes - Vehicles* [Data set]. Chicago Data Portal. https://data.cityofchicago.org/d/68nd-jvt3

- City of Chicago. (n.d.). *Traffic Crashes - People* [Data set]. Chicago Data Portal. https://data.cityofchicago.org/d/u6pd-qa9d

### Software
- Python Software Foundation. (n.d.). *Python* [Computer software].
  https://www.python.org/

- pandas development team. (n.d.). *pandas* (Version 3.0.6)
  [Computer software]. https://pandas.pydata.org/

- Requests contributors. (n.d.). *Requests* (Version 2.34.2)
  [Computer software]. https://requests.readthedocs.io/

- Matplotlib development team. (2026). *Matplotlib* (Version 3.11.2) [Computer software]. https://matplotlib.org/
