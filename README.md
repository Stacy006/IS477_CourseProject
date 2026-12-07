# Chicago Traffic Crashes in 2024

## Contributors

- Stacy Yang
- Zijian Chen
- Allen Wang
- Netsh Sasikumar Lathaasri

### Individual Contributions

- **Stacy Yang:** Data acquisition, SHA-256 integrity verification, raw data preservation and automated retrieval, Crashes data quality assessment and cleaning, data dictionary development, and machine-readable metadata creation.

<!-- Zijian Chen: Add final contributions. -->

- **Allen Wang:** Conducted Vehicles data quality assessment and cleaning, standardized identifiers and vehicle classifications, implemented post-cleaning validation, developed the automated run-all workflow, documented software dependencies, and prepared data reuse and software licensing documentation. Tested the data curation workflow from integrity verification through post-integration quality assessment.

<!-- Netsh Sasikumar Lathaasri: Add final contributions. -->

- **Netsh Sasikumar Lathaasri:** Integrated the cleaned Crashes, Vehicles, and People datasets with [integrate_data.py](integrate_data.py), documented the dataset relationships and join keys, and built the post-integration quality checks in [assess_integration.py](assess_integration.py). Wrote the [Integration Quality Report](docs/integration_quality_report.md), found and helped resolve the missing `vehicle_id` problem in the cleaned Vehicles file, and updated the integration scripts to use the preserved Box datasets instead of the API.

<!-- 500–600 words: motivation, research questions, approach, and key findings. -->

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

SHA-256 checksums were calculated for the preserved raw datasets to establish reference values for file integrity verification. These checksums allow downloaded files to be compared against the original preserved copies.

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

Allen's first cleaned Vehicles file did not keep `vehicle_id`, so the Vehicles join was not possible. Allen updated his Vehicles scripts to keep it. I then changed `integrate_data.py` to read his cleaned file and added a check that every `vehicle_id` equals the raw value for the same `crash_unit_id`. All results stayed the same.

Crash and vehicle values repeat for every person in the same crash or vehicle. Count crashes and vehicles from the Crashes and Vehicles datasets, not from the integrated file.

### Ethical and Legal Considerations
All three datasets are publicly available through the Chicago Data Portal and are subject to the City of Chicago's Data Terms of Use. The original data sources are properly cited, and their applicable reuse terms are documented in [DATA_LICENSE.md](DATA_LICENSE.md).

The project uses the datasets for educational and research purposes. Original data are preserved separately from cleaned and integrated datasets to maintain transparency and prevent unintended modifications to source records.

Although the datasets are publicly available, the project respects individual privacy by focusing on aggregated injury patterns rather than attempting to identify individuals involved in traffic crashes.

The software developed by the project team is intended to be released under the [MIT License](LICENSE), subject to agreement among the contributors. This license does not apply to the
original City of Chicago datasets.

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

### Post-integration Data Quality Assessment

The [assess_integration.py](assess_integration.py) script checks the integrated dataset on the four quality dimensions. All eight validation checks in [validation.csv](results/integration/validation.csv) passed. Full tables are in [results/integration/](results/integration) and the [Integration Quality Report](docs/integration_quality_report.md).

- **Consistency:** All 246,702 People records are kept, with no duplicate `person_id` and no extra rows from the joins. There are no duplicate keys in Crashes or Vehicles. Crash dates in People match Crashes for all records and match Vehicles for all 240,716 linked records.

- **Completeness:** All People records matched a crash. Of 246,702 people, 240,716 linked to a vehicle. Another 5,940 have no `vehicle_id` as expected, because they are pedestrians, cyclists, or non-motor-vehicle users. The remaining 46 (37 drivers and 9 non-contact-vehicle records) have no `vehicle_id` in the source data. They are kept and labeled `NO_VEHICLE_ID_UNEXPECTED`. No person with a `vehicle_id` failed to match. In the other direction, 28,363 vehicle units have no person record (parked, driverless, or disabled vehicles), and 249 crashes have no People records.

- **Accuracy:** Injury counts from People match the Crashes injury fields for all 111,807 crashes that have injury data, in every injury category. This shows the datasets agree with each other. It does not prove the injuries were recorded correctly.
- **Timeliness:** All crash dates in the three datasets are in 2024. The raw files do not store a download date or a portal update date, so this check uses crash dates and SHA-256 values. The Box files are fixed copies, so repeated downloads give the same data, but the live portal may have changed since.

For Research Question 2, 147,010 drivers and passengers are in passenger cars and 40,093 are in SUVs. Another 53,595 are excluded because their vehicle type is another type or unknown, and 37 drivers are excluded because they have no vehicle link. These are eligibility counts, not analysis results.

The Box files differ slightly from our first API download. One crash was updated at the source, so its two units and two people have new IDs. No counts or check results changed.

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
- **Missing values:** Distinguished missing, unknown, andnon-applicable vehicle types without imputing values.
- **Classification:** Grouped vehicles into PASSENGER_CAR, SUV, and OTHER_OR_UNRESOLVED.
- **Identifiers:** Retained vehicle IDs and crash unit IDs to support dataset linkage.

All 228,316 records were preserved, including 136,486 passenger cars, 35,781 SUVs, and 56,049 other or unresolved units. A separate comparison dataset contains 172,267 passenger cars and SUVs.

All ten post-cleaning validation checks passed, confirming record preservation, classification consistency, and identifier integrity.

See the [Vehicles Data Quality Report](vehicles_data_quality_report.md) for detailed methods and results.

### People Dataset

## Findings

<!-- Approximately 500 words in total. Include numerical results and at least one visualization. -->

### Research Question 1

How do injury proportions and injury severity distributions differ among pedestrians, cyclists, drivers, and passengers in recorded Chicago traffic crashes in 2024?

### Research Question 2

Among drivers and passengers, how do injury proportions differ between passenger-car and SUV occupants?

## Future Work

<!-- 500–1,000 words. -->

## Challenges

One challenge was maintaining reproducibility when working with continuously updated public datasets. Repeated API requests may return different records over time, making it difficult to reproduce the same analytical results. To address this issue, fixed copies of the raw datasets were preserved in Box, and an automated download script was developed to retrieve these files.

Another challenge was distinguishing genuine data quality problems from missing or unusual values that may be valid in specific circumstances. For example, missing work-zone information may reflect non-applicability rather than incomplete reporting. Instead of making unsupported corrections, the project retained the original values and introduced quality flags where appropriate.

Developing a comprehensive data dictionary also required careful comparison between the raw CSV files and official source metadata. Fields without official descriptions were explicitly documented to avoid introducing unsupported interpretations.

<!-- Other team members: Add challenges related to vehicle and people data processing, integration, analysis, and workflow reproducibility. -->


Another challenge was maintaining consistent vehicle identifiers across datasets. Capitalization differences and the initial omission of vehicle IDs complicated integration. These issues were resolved by standardizing crash identifiers and retaining vehicle IDs during cleaning.

Missing and unknown vehicle classifications were preserved rather than estimated. Additionally, separating assessment and cleaning into individual scripts and using fixed data snapshots improved workflow automation and reproducibility.

For integration, the main challenge was linking People to Vehicles. Allen's first cleaned Vehicles file did not keep `vehicle_id`, and the crash ID capitalization differed between files. I standardized the IDs, documented the problem in the status report, and switched to Allen's updated file once it kept `vehicle_id`. Another challenge was that 46 people have no `vehicle_id` in the source data, including 37 drivers. I kept them, labeled them, and excluded them from the passenger-car and SUV comparison rather than guessing their vehicles. Finally, when the team moved to the Box files, I reran the full workflow from the Box downloads to confirm the integration results did not change.

## Reproducing

### Software Requirements and Dependencies
The workflow was tested using Python 3.14 and the following packages:

- pandas (3.0.6)
- requests (2.34.2)

Package versions are specified in [requirements.txt](requirements.txt).

Install the dependencies using: python -m pip install -r requirements.txt
### Data Retrieval
The original datasets are preserved in a [Box shared folder](https://uofi.box.com/s/um4f1xj6sn85lqd67gpy63hrfddvdmsm).

The [download_data.py](download_data.py) script automatically downloads the three datasets into data/raw/ and calculates their SHA-256 checksums.

Preserved snapshots ensure that repeated executions use consistent input data.
### Automated Workflow
The [run_all.py](run_all.py) script coordinates the complete workflow through separate Python scripts in the following order:

1. Data retrieval and integrity checks.
2. Pre-integration quality assessment.
3. Data cleaning.
4. Data integration.
5. Post-integration quality assessment.
6. Data analysis and visualization.

To execute the workflow, run: python run_all.py

To test data curation using existing raw datasets, run: python run_all.py --skip-download --curation-only

The data curation workflow was successfully reproduced from a fresh GitHub clone using a new Python 3.14 virtual environment. All ten curation stages, including automated data retrieval, completed without code or path modifications.

The SHA-256 checksums of the cleaned and integrated datasets matched those generated during the previous execution. The workflow automatically stops if a script fails.
### Expected Outputs
The data curation workflow generates the following outputs:

- Raw datasets in data/raw/.
- Cleaned datasets in data/processed/.
- Data quality and validation reports.
- An integrated dataset in data/integrated/ containing
  246,702 records and 72 columns.
- Integration assessment results in results/integration/.

All ten Vehicles cleaning validation checks and all eight post-integration validation checks passed successfully.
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

### Additional References
