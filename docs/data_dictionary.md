# Data Dictionary

## Overview

This data dictionary documents the raw, processed, and integrated datasets used in the Chicago Traffic Crashes in 2024 project.

The original variable names and data types are based on the preserved CSV files and the official metadata provided by the City of Chicago Data Portal. Derived variables are documented according to the project's cleaning and integration scripts.

The data types listed for raw variables represent the official Socrata metadata types rather than inferred pandas data types. CSV files do not enforce data types. Identifiers should be treated as strings when performing joins.

Missing values should not automatically be interpreted as zero, false, or the absence of an injury.

## 1. Dataset Overview

| Dataset | Unit of Observation | Rows | Original Columns |
| --- | --- | ---: | ---: |
| Crashes | Individual traffic crash | 112,056 | 49 |
| Vehicles | Individual unit involved in a crash | 228,316 | 71 |
| People | Individual person involved in a crash | 246,702 | 29 |

The three raw datasets contain 149 original variables in total.

## 2. Raw Data Dictionary

### 2.1 Crashes Dataset

- File: `data/raw/crashes_2024.csv`
- Primary identifier: `crash_record_id`
- Source: [Traffic Crashes - Crashes](https://data.cityofchicago.org/d/85ca-t3if)
- Official metadata: [Crashes Metadata](https://data.cityofchicago.org/api/views/85ca-t3if)

| Variable | Data Type | Description |
| --- | --- | --- |
| `crash_record_id` | text | Unique crash identifier used to link records across the three datasets. |
| `crash_date_est_i` | text | Indicates whether the crash date was estimated when the crash was reported after the event. |
| `crash_date` | calendar_date | Crash date and time recorded by the reporting officer. |
| `posted_speed_limit` | number | Posted speed limit recorded by the reporting officer. |
| `traffic_control_device` | text | Traffic control device present at the crash location. |
| `device_condition` | text | Reported condition of the traffic control device. |
| `weather_condition` | text | Reported weather conditions at the time of the crash. |
| `lighting_condition` | text | Reported lighting conditions at the time of the crash. |
| `first_crash_type` | text | Classification of the first collision in the crash. |
| `trafficway_type` | text | Reported type of trafficway at the crash location. |
| `lane_cnt` | number | Number of through lanes across both directions, excluding turning lanes; zero indicates an intersection. |
| `alignment` | text | Reported roadway alignment at the crash location. |
| `roadway_surface_cond` | text | Reported condition of the road surface. |
| `road_defect` | text | Roadway defects identified by the reporting officer. |
| `report_type` | text | Administrative category of the crash report, such as at-scene, desk, or amended report. |
| `crash_type` | text | General crash severity category: injury and/or towing, or no injury/drive away. |
| `intersection_related_i` | text | Indicates whether an intersection contributed to the crash, not necessarily whether the crash occurred inside an intersection. |
| `private_property_i` | text | Indicates whether the crash began or initial contact occurred outside the public right-of-way. |
| `hit_and_run_i` | text | Indicates whether a responsible driver left without exchanging information or providing assistance. |
| `damage` | text | Estimated property damage category recorded by the reporting officer. |
| `date_police_notified` | calendar_date | Date and time when police were notified of the crash. |
| `prim_contributory_cause` | text | Primary contributing factor identified by the reporting officer. |
| `sec_contributory_cause` | text | Secondary contributing factor identified by the reporting officer. |
| `street_no` | number | Street address number associated with the crash location. |
| `street_direction` | text | Directional component of the street address, such as N, E, S, or W. |
| `street_name` | text | Street name associated with the crash location. |
| `beat_of_occurrence` | number | Chicago Police Department beat identifier for the crash location. |
| `photos_taken_i` | text | Indicates whether police photographs were taken at the crash location. |
| `statements_taken_i` | text | Indicates whether statements were collected from involved units. |
| `dooring_i` | text | Indicates whether a vehicle occupant opening a door into a cyclist's path caused the crash. |
| `work_zone_i` | text | Indicates whether the crash occurred within an active work zone. |
| `work_zone_type` | text | Classification of the work zone, when applicable. |
| `workers_present_i` | text | Indicates whether construction workers were present in an active work zone. |
| `num_units` | number | Number of independently moving or otherwise distinct traffic units involved in the crash. |
| `crash_month` | number | Month extracted from the crash date. |
| `most_severe_injury` | text | Highest reported injury severity among people involved in the crash. |
| `injuries_total` | number | Total number of people with fatal, incapacitating, non-incapacitating, or possible injuries. |
| `injuries_fatal` | number | Number of people sustaining fatal injuries. |
| `injuries_incapacitating` | number | Number of people sustaining serious injuries that prevent normal activities. |
| `injuries_non_incapacitating` | number | Number of people sustaining observable injuries that are neither fatal nor incapacitating. |
| `injuries_reported_not_evident` | number | Number of people with possible or reported injuries that are not necessarily observable. |
| `injuries_no_indication` | number | Number of people with no reported indication of injury. |
| `injuries_unknown` | number | Number of people whose injury status is unknown. |
| `crash_hour` | number | Hour extracted from the crash date and time. |
| `crash_day_of_week` | number | Day of the week extracted from the crash date, with Sunday coded as 1. |
| `idot_control_no` | text | Ten-digit crash report identifier assigned by the Illinois Department of Transportation. Amendments to the same report retain the identifier. |
| `latitude` | number | Latitude of the crash location derived from the reported address. |
| `longitude` | number | Longitude of the crash location derived from the reported address. |
| `location` | point | Geographic point representing the crash location. |

**Metadata note:** The official display name associated with `private_property_i` is `NOT_RIGHT_OF_WAY_I`. This dictionary uses the actual field name in the preserved CSV.

The official metadata also contains a computed ZIP code boundary field that is not present in the project's raw CSV and is therefore excluded from this dictionary.

### 2.2 Vehicles Dataset

- File: `data/raw/vehicles_2024.csv`
- Primary identifier: `crash_unit_id`
- Crash linkage identifier: `crash_record_id`
- Project vehicle linkage fields: `crash_record_id` and `vehicle_id`
- Source: [Traffic Crashes - Vehicles](https://data.cityofchicago.org/d/68nd-jvt3)
- Official metadata: [Vehicles Metadata](https://data.cityofchicago.org/api/views/68nd-jvt3)

A unit may represent a motor vehicle, pedestrian, bicycle, or another transportation unit involved in a crash. Therefore, not every vehicle-specific variable is applicable to every record.

The official metadata does not provide descriptions for 52 of the 71 original variables. These variables are explicitly marked below. Where a general interpretation is apparent from the field name, it is provided as a descriptive label rather than a verified official definition. Exact coding rules and measurement units are not assumed.

| Variable | Data Type | Description |
| --- | --- | --- |
| `crash_unit_id` | number | Unique identifier for an individual unit record. |
| `crash_record_id` | text | Crash identifier used to link records with the Crashes and People datasets. |
| `crash_date` | calendar_date | Crash date and time recorded by the reporting officer. |
| `unit_no` | number | Unit identifier within an individual crash report. |
| `unit_type` | text | Classification of the transportation unit involved in the crash. |
| `num_passengers` | number | Number of passengers in the vehicle, excluding the driver. |
| `vehicle_id` | number | Vehicle identifier used in the project's composite join key. No official description provided. |
| `cmrc_veh_i` | text | Commercial vehicle indicator. No official description provided. |
| `make` | text | Vehicle manufacturer or brand, when applicable. |
| `model` | text | Vehicle model, when applicable. |
| `lic_plate_state` | text | State that issued the vehicle's license plate. |
| `vehicle_year` | number | Vehicle model year, when applicable. |
| `vehicle_defect` | text | Vehicle defect information. No official description provided. |
| `vehicle_type` | text | Classification of the vehicle, when applicable. |
| `vehicle_use` | text | Normal use of the vehicle, when applicable. |
| `travel_direction` | text | Reported direction of travel before the crash. |
| `maneuver` | text | Reported action or maneuver of the unit before the crash. |
| `towed_i` | text | Indicates whether the vehicle was towed. |
| `fire_i` | text | Vehicle fire indicator. No official description provided. |
| `occupant_cnt` | number | Number of people in the unit, as recorded by the reporting officer. |
| `exceed_speed_limit_i` | text | Indicates whether the unit was exceeding the speed limit, according to the reporting officer. |
| `towed_by` | text | Entity responsible for towing the unit, when applicable. |
| `towed_to` | text | Destination to which the unit was towed, when applicable. |
| `area_00_i` | text | Vehicle damage area code 00. No official description provided. |
| `area_01_i` | text | Vehicle damage area code 01. No official description provided. |
| `area_02_i` | text | Vehicle damage area code 02. No official description provided. |
| `area_03_i` | text | Vehicle damage area code 03. No official description provided. |
| `area_04_i` | text | Vehicle damage area code 04. No official description provided. |
| `area_05_i` | text | Vehicle damage area code 05. No official description provided. |
| `area_06_i` | text | Vehicle damage area code 06. No official description provided. |
| `area_07_i` | text | Vehicle damage area code 07. No official description provided. |
| `area_08_i` | text | Vehicle damage area code 08. No official description provided. |
| `area_09_i` | text | Vehicle damage area code 09. No official description provided. |
| `area_10_i` | text | Vehicle damage area code 10. No official description provided. |
| `area_11_i` | text | Vehicle damage area code 11. No official description provided. |
| `area_12_i` | text | Vehicle damage area code 12. No official description provided. |
| `area_99_i` | text | Vehicle damage area code 99. No official description provided. |
| `first_contact_point` | text | Initial contact point information. No official description provided. |
| `cmv_id` | number | Commercial motor vehicle identifier. No official description provided. |
| `usdot_no` | text | U.S. Department of Transportation number. No official description provided. |
| `ccmc_no` | text | CCMC number. No official description provided. |
| `ilcc_no` | text | Illinois Commerce Commission number. No official description provided. |
| `commercial_src` | text | Commercial vehicle source information. No official description provided. |
| `gvwr` | text | Gross vehicle weight rating information. No official description provided. |
| `carrier_name` | text | Motor carrier name. No official description provided. |
| `carrier_state` | text | Motor carrier state. No official description provided. |
| `carrier_city` | text | Motor carrier city. No official description provided. |
| `hazmat_placards_i` | text | Hazardous materials placard indicator. No official description provided. |
| `hazmat_name` | text | Hazardous material name. No official description provided. |
| `un_no` | text | UN hazardous material identification number. No official description provided. |
| `hazmat_present_i` | text | Hazardous materials presence indicator. No official description provided. |
| `hazmat_report_i` | text | Hazardous materials report indicator. No official description provided. |
| `hazmat_report_no` | text | Hazardous materials report number. No official description provided. |
| `mcs_report_i` | text | Motor carrier safety report indicator. No official description provided. |
| `mcs_report_no` | text | Motor carrier safety report number. No official description provided. |
| `hazmat_vio_cause_crash_i` | text | Indicator concerning hazardous materials violations as a crash cause. No official description provided. |
| `mcs_vio_cause_crash_i` | text | Indicator concerning motor carrier safety violations as a crash cause. No official description provided. |
| `idot_permit_no` | text | Illinois Department of Transportation permit number. No official description provided. |
| `wide_load_i` | text | Wide-load indicator. No official description provided. |
| `trailer1_width` | text | First trailer width information. No official description or measurement unit provided. |
| `trailer2_width` | text | Second trailer width information. No official description or measurement unit provided. |
| `trailer1_length` | number | First trailer length information. No official description or measurement unit provided. |
| `trailer2_length` | number | Second trailer length information. No official description or measurement unit provided. |
| `total_vehicle_length` | number | Total vehicle length information. No official description or measurement unit provided. |
| `axle_cnt` | number | Vehicle axle count. No official description provided. |
| `vehicle_config` | text | Vehicle configuration information. No official description provided. |
| `cargo_body_type` | text | Cargo body classification. No official description provided. |
| `load_type` | text | Vehicle load classification. No official description provided. |
| `hazmat_out_of_service_i` | text | Hazardous materials out-of-service indicator. No official description provided. |
| `mcs_out_of_service_i` | text | Motor carrier safety out-of-service indicator. No official description provided. |
| `hazmat_class` | text | Hazardous materials classification. No official description provided. |

### 2.3 People Dataset

- File: `data/raw/people_2024.csv`
- Primary identifier: `person_id`
- Crash linkage identifier: `crash_record_id`
- Project vehicle linkage fields: `crash_record_id` and `vehicle_id`
- Source: [Traffic Crashes - People](https://data.cityofchicago.org/d/u6pd-qa9d)
- Official metadata: [People Metadata](https://data.cityofchicago.org/api/views/u6pd-qa9d)

Each record represents an individual person involved in a crash, including drivers, passengers, pedestrians, cyclists, and other roadway users.

| Variable | Data Type | Description |
| --- | --- | --- |
| `person_id` | text | Unique person record identifier. The P prefix identifies passengers, while the O prefix identifies other involved people. |
| `person_type` | text | Classification of the roadway user involved in the crash. |
| `crash_record_id` | text | Crash identifier used to link records across the three datasets. |
| `vehicle_id` | text | Vehicle linkage identifier. Official metadata refers to Vehicles.crash_unit_id, but the project uses Vehicles.vehicle_id within the same crash. See Section 4. |
| `crash_date` | calendar_date | Crash date and time recorded by the reporting officer. |
| `seat_no` | text | Coded seating position of a motor vehicle occupant. See the seating position codes below. |
| `city` | text | City of residence of the person involved in the crash. |
| `state` | text | State of residence of the person involved in the crash. |
| `zipcode` | text | Residential ZIP code of the person involved in the crash. |
| `sex` | text | Gender recorded by the reporting officer. |
| `age` | number | Age of the person involved in the crash. |
| `drivers_license_state` | text | State that issued the person's driver's license. |
| `drivers_license_class` | text | Classification of the person's driver's license. |
| `safety_equipment` | text | Safety equipment used by the occupant, when applicable. |
| `airbag_deployed` | text | Airbag deployment status for the vehicle occupant. |
| `ejection` | text | Whether the occupant was ejected, trapped, or extricated following the crash. |
| `injury_classification` | text | Reported injury severity of the individual person. |
| `hospital` | text | Hospital to which an injured person was transported. |
| `ems_agency` | text | Emergency medical services agency responsible for transporting the injured person. |
| `ems_run_no` | text | Emergency medical services run number. |
| `driver_action` | text | Driver action identified by the reporting officer as contributing to the crash. |
| `driver_vision` | text | Reported obstruction of the driver's vision at the time of the crash. |
| `physical_condition` | text | Apparent physical condition of the driver, as observed by the reporting officer. |
| `pedpedal_action` | text | Action of a pedestrian or cyclist at the time of the crash. |
| `pedpedal_visibility` | text | Visibility-related information concerning pedestrians or cyclists and their safety equipment. |
| `pedpedal_location` | text | Location of the pedestrian or cyclist at the time of the crash. |
| `bac_result` | text | Status of blood alcohol concentration testing. |
| `bac_result_value` | number | Blood alcohol concentration test result, primarily for drivers; fatal crashes may include pedestrian or cyclist results. |
| `cell_phone_use` | text | Reported cellphone use at the time of the crash. |

#### Seating Position Codes

The official metadata defines the following values for `seat_no`.

| Code | Meaning |
| --- | --- |
| 1 | Driver |
| 2 | Center front |
| 3 | Front passenger |
| 4 | Second row left |
| 5 | Second row center |
| 6 | Second row right |
| 7 | Enclosed passengers |
| 8 | Exposed passengers |
| 9 | Unknown position |
| 10 | Third row left |
| 11 | Third row center |
| 12 | Third row right |

## 3. Derived Variables

The following variables are generated by the project's cleaning scripts rather than provided directly by the City of Chicago.

The listed data types describe their logical meaning before CSV serialization. Quality flags identify potential data quality concerns rather than independently verified errors.

### 3.1 Crashes Derived Variables

- Script: [clean_crashes.py](../clean_crashes.py)
- Output: `data/processed/crashes_2024_clean.csv`

All 49 original variables are retained, and three derived variables are added.

| Variable | Data Type | Description |
| --- | --- | --- |
| `injury_type_conflict` | Boolean | True when crash_type is NO INJURY / DRIVE AWAY but injuries_total is greater than zero. |
| `notification_delay_hours` | Number | Difference between the police notification timestamp and crash timestamp, measured in hours. |
| `late_notification` | Boolean | True when notification_delay_hours exceeds 24 hours. |

These variables document potential inconsistencies and reporting delays without removing the original records.

### 3.2 Vehicles Derived Variables

- Assessment script: [vehicle_assessment.py](../vehicle_assessment.py)
- Cleaning script: [clean_vehicles.py](../clean_vehicles.py)
- Main output: `data/processed/vehicles_2024_cleaned.csv`
- Filtered output: `data/processed/cars_vs_suvs_2024.csv`

Both the Vehicles assessment and cleaning scripts read the preserved raw CSV snapshots. The cleaning script selects the following seven original Vehicles variables:

- `crash_unit_id`
- `crash_record_id`
- `unit_no`
- `crash_date`
- `unit_type`
- `vehicle_type`
- `vehicle_id`

The selected fields are trimmed, and `crash_record_id`, `unit_type`, and `vehicle_type` are converted to uppercase.

Six derived variables are added to the selected fields.

| Variable | Data Type | Description |
| --- | --- | --- |
| `date_parsed` | Datetime | Parsed crash_date value. Unparseable dates are represented as missing values. |
| `duplicate_unit` | Boolean | True when a nonblank crash_unit_id occurs more than once. |
| `duplicate_pair` | Boolean | True when a nonblank crash_unit_id belongs to a duplicated crash_record_id and crash_unit_id pair. |
| `crash_link` | Boolean | True when the crash identifier maps to a nonmissing crash date in the reference Crashes data. |
| `type_status` | Category | Classification of vehicle_type as REPORTED, MISSING, UNKNOWN, or NOT_APPLICABLE. |
| `vehicle_group` | Category | Classification of the vehicle as PASSENGER_CAR, SUV, or OTHER_OR_UNRESOLVED. |

#### Vehicle Type Status

| Value | Meaning |
| --- | --- |
| `REPORTED` | A vehicle type is reported and is not classified as missing, unknown, or not applicable. |
| `MISSING` | The vehicle type is blank and is not classified as structurally not applicable. |
| `UNKNOWN` | The vehicle type contains a recognized unknown-value label. |
| `NOT_APPLICABLE` | The vehicle type contains a recognized not-applicable label, or the vehicle type is blank for a pedestrian, bicycle, or non-motor vehicle unit. |

#### Vehicle Group Classification

| Original vehicle_type | Derived vehicle_group |
| --- | --- |
| `PASSENGER` | `PASSENGER_CAR` |
| `SUV` | `SUV` |
| `SPORT UTILITY VEHICLE (SUV)` | `SUV` |
| All other values | `OTHER_OR_UNRESOLVED` |

The filtered output retains passenger-car and SUV records that satisfy the script's identifier, duplication, crash linkage, and year-selection checks.

**Implementation note:** Both `vehicle_assessment.py` and `clean_vehicles.py` use the preserved raw CSV snapshots rather than retrieving new records from the Chicago Data Portal API.

The cleaned Vehicles dataset retains all 228,316 records and contains 13 variables: seven selected original variables and six derived variables. The filtered passenger-car and SUV comparison dataset contains 172,267 records.

All ten post-cleaning validation checks passed, as documented in the [Vehicles Cleaning Validation Results](../vehicles_results/vehicles_cleaning_validation.csv).

### 3.3 People Derived Variables

- Cleaning script: [clean_people.py](../clean_people.py)
- Shared assessment rules: [assess_people.py](../assess_people.py)
- Output: `data/processed/people_2024_clean.csv`

All 29 original variables are retained. Identifiers and selected analytical categories are standardized, and valid crash dates are formatted consistently.

Five analytical variables and fifteen quality flags are added.

#### Analytical Variables

| Variable | Data Type | Description |
| --- | --- | --- |
| `road_user_group` | Category | Classifies people as DRIVER, PASSENGER, PEDESTRIAN, BICYCLE, or OTHER_OR_UNRESOLVED. |
| `injury_classification_status` | Category | Classifies the original injury value as KNOWN, MISSING, UNKNOWN, NOT_APPLICABLE, or UNRECOGNIZED. |
| `injury_known` | Boolean | True when injury_classification_status is KNOWN. |
| `injured` | Nullable Boolean | True for recognized injury categories, False for NO INDICATION OF INJURY, and missing for unresolved classifications. |
| `injury_severity` | Nullable Category | Standardized injury severity category. Unresolved injury classifications remain missing. |

#### Road User Classification

| Original person_type | Derived road_user_group |
| --- | --- |
| `DRIVER` | `DRIVER` |
| `PASSENGER` | `PASSENGER` |
| `PEDESTRIAN` | `PEDESTRIAN` |
| `BICYCLE` | `BICYCLE` |
| All other values | `OTHER_OR_UNRESOLVED` |

#### Injury Classification Status

| Value | Meaning |
| --- | --- |
| `KNOWN` | One of the five recognized injury classifications. |
| `MISSING` | Blank injury classification. |
| `UNKNOWN` | Recognized unknown-value label. |
| `NOT_APPLICABLE` | Recognized not-applicable label. |
| `UNRECOGNIZED` | Nonblank value outside the recognized injury and missing-value categories. |

#### Injury Severity Classification

| Original injury_classification | Derived injury_severity | injured |
| --- | --- | --- |
| `FATAL` | `FATAL` | True |
| `INCAPACITATING INJURY` | `INCAPACITATING` | True |
| `NONINCAPACITATING INJURY` | `NONINCAPACITATING` | True |
| `REPORTED, NOT EVIDENT` | `REPORTED_NOT_EVIDENT` | True |
| `NO INDICATION OF INJURY` | `NO_INJURY` | False |
| Missing or unresolved values | Missing | Missing |

Unknown injury classifications are not automatically treated as uninjured individuals.

#### Data Quality Flags

| Variable | Data Type | Description |
| --- | --- | --- |
| `quality_missing_person_id` | Boolean | True when person_id is blank. |
| `quality_missing_person_type` | Boolean | True when person_type is blank. |
| `quality_missing_crash_record_id` | Boolean | True when crash_record_id is blank. |
| `quality_missing_vehicle_id` | Boolean | True when vehicle_id is blank. |
| `quality_missing_crash_date` | Boolean | True when crash_date is blank. |
| `quality_missing_injury_classification` | Boolean | True when injury_classification is blank. |
| `quality_unusual_person_id` | Boolean | True when a nonblank person_id does not match the pattern `[OP][0-9]+`. |
| `quality_unusual_crash_record_id` | Boolean | True when a nonblank crash_record_id does not match the pattern `[A-F0-9]{128}`. |
| `quality_unusual_vehicle_id` | Boolean | True when a nonblank vehicle_id does not match the pattern `[0-9]+`. |
| `quality_duplicate_person_id` | Boolean | True when a nonblank person_id occurs more than once. |
| `quality_unrecognized_person_type` | Boolean | True when person_type is outside the recognized person types and accepted missing, unknown, or not-applicable categories. |
| `quality_unrecognized_injury_classification` | Boolean | True when injury_classification_status is UNRECOGNIZED. |
| `quality_invalid_crash_date` | Boolean | True when a nonblank crash_date cannot be parsed. |
| `quality_outside_selected_year` | Boolean | True when a valid crash date falls outside the selected year, which defaults to 2024. |
| `quality_occupant_missing_vehicle_id` | Boolean | True when a driver or passenger has a blank vehicle_id. |

These flags preserve information about potential quality issues without automatically excluding affected records from the cleaned dataset.

A missing vehicle identifier may be structurally appropriate for some roadway users and should not automatically be interpreted as a data error.

## 4. Integrated Dataset

- Script: [integrate_data.py](../integrate_data.py)
- Output: `data/integrated/people_crashes_vehicles_2024.csv`
- Unit of observation: Individual person involved in a crash.

The integrated dataset uses the cleaned People dataset as its base table and incorporates selected crash-level and vehicle-level variables through left joins.

### 4.1 Dataset Relationships and Join Keys

| Dataset | Identifier | Role |
| --- | --- | --- |
| Crashes | `crash_record_id` | Unique crash identifier and crash lookup key. |
| Vehicles | `crash_unit_id` | Unique identifier for an individual transportation unit. |
| Vehicles | `crash_record_id`, `vehicle_id` | Composite vehicle lookup key used by the project. |
| People | `person_id` | Unique identifier for an individual person record. |
| People | `crash_record_id` | Links a person to the corresponding crash. |
| People | `crash_record_id`, `vehicle_id` | Links a person to the corresponding vehicle record when available. |

The integration script performs the following joins:

1. People to Crashes using `crash_record_id`.
2. People to Vehicles using the composite key consisting of `crash_record_id` and `vehicle_id`.

Both joins are left joins to preserve the person-level unit of observation.

Identifiers are standardized before integration. Blank vehicle identifiers are excluded from the Vehicles lookup table to prevent unintended matches.

The integration script checks lookup-key uniqueness and verifies that the number of People records is preserved during integration.

#### Vehicle Identifier Metadata Discrepancy

The official People metadata describes `vehicle_id` as corresponding to `crash_unit_id` in the Vehicles dataset.

However, the project's People assessment script documents a discrepancy between this description and the identifiers in the preserved 2024 data snapshot.

Accordingly, the project uses the following composite relationship:

`People(crash_record_id, vehicle_id)` to `Vehicles(crash_record_id, vehicle_id)`.

The Vehicles variable `crash_unit_id` remains a separate unit identifier and is not substituted for `vehicle_id` during integration.

### 4.2 Imported Crashes Variables

Selected Crashes variables are renamed using the `crashes_` prefix to distinguish them from person-level and vehicle-level variables.

Their definitions remain the same as those documented in Sections 2.1 and 3.1.

| Integrated Variable | Original Variable |
| --- | --- |
| `crashes_crash_date` | `crash_date` |
| `crashes_crash_type` | `crash_type` |
| `crashes_most_severe_injury` | `most_severe_injury` |
| `crashes_num_units` | `num_units` |
| `crashes_injuries_total` | `injuries_total` |
| `crashes_injuries_fatal` | `injuries_fatal` |
| `crashes_injuries_incapacitating` | `injuries_incapacitating` |
| `crashes_injuries_non_incapacitating` | `injuries_non_incapacitating` |
| `crashes_injuries_reported_not_evident` | `injuries_reported_not_evident` |
| `crashes_injuries_no_indication` | `injuries_no_indication` |
| `crashes_injuries_unknown` | `injuries_unknown` |
| `crashes_injury_type_conflict` | `injury_type_conflict` |
| `crashes_late_notification` | `late_notification` |

### 4.3 Imported Vehicles Variables

Selected Vehicles variables are renamed using the `vehicles_` prefix.

Their definitions remain the same as those documented in Sections 2.2 and 3.2.

| Integrated Variable | Original Variable |
| --- | --- |
| `vehicles_crash_unit_id` | `crash_unit_id` |
| `vehicles_unit_no` | `unit_no` |
| `vehicles_unit_type` | `unit_type` |
| `vehicles_vehicle_type` | `vehicle_type` |
| `vehicles_crash_date` | `crash_date` |
| `vehicles_type_status` | `type_status` |
| `vehicles_vehicle_group` | `vehicle_group` |

### 4.4 Integration-Specific Variables

Three additional variables are generated during integration.

| Variable | Data Type | Description |
| --- | --- | --- |
| `crash_link_status` | Category | Indicates whether a People record successfully matches a Crashes record. |
| `vehicle_link_status` | Category | Indicates whether a People record successfully matches a Vehicles record or has an expected or unexpected missing vehicle identifier. |
| `rq2_vehicle_group` | Category | Classifies people for the passenger-car and SUV injury comparison in Research Question 2. |

#### Crash Link Status

| Value | Meaning |
| --- | --- |
| `MATCHED` | A corresponding Crashes record was found. |
| `UNMATCHED` | No corresponding Crashes record was found. |

#### Vehicle Link Status

| Value | Meaning |
| --- | --- |
| `MATCHED` | A corresponding Vehicles record was found using the composite join key. |
| `UNMATCHED` | A vehicle identifier is present, but no corresponding Vehicles record was found. |
| `NO_VEHICLE_ID_EXPECTED` | A vehicle identifier is absent for a pedestrian, bicycle, or non-motor vehicle record. |
| `NO_VEHICLE_ID_UNEXPECTED` | A vehicle identifier is absent for another person type. |

#### Research Question 2 Vehicle Group

| Value | Meaning |
| --- | --- |
| `PASSENGER_CAR` | Driver or passenger linked to a vehicle classified as PASSENGER_CAR. |
| `SUV` | Driver or passenger linked to a vehicle classified as SUV. |
| `NOT_OCCUPANT` | Person is not classified as a driver or passenger. |
| `EXCLUDED_NO_VEHICLE_LINK` | Driver or passenger without a successful vehicle linkage. |
| `EXCLUDED_OTHER_OR_UNRESOLVED_TYPE` | Driver or passenger linked to a vehicle outside the two target vehicle groups. |

### 4.5 Integrated Dataset Structure

Based on the supplied cleaning and integration scripts, the expected integrated schema consists of:

| Component | Number of Variables |
| --- | ---: |
| Original People variables | 29 |
| Derived People variables | 20 |
| Imported Crashes variables | 13 |
| Imported Vehicles variables | 7 |
| Integration-specific variables | 3 |
| Total | 72 |

Temporary merge indicators are removed before the integrated dataset is saved.

The expected column count describes the schema produced by the supplied scripts. It does not constitute an independent verification of the final integrated output.

Crash-level variables may be repeated across multiple people associated with the same crash. Similarly, vehicle-level variables may be repeated across multiple occupants of the same vehicle. These repeated values should not be interpreted as independent crashes or vehicles when calculating aggregate statistics.

## 5. Data Interpretation Notes

- The raw datasets represent police-reported traffic crashes rather than every traffic incident occurring in Chicago.
- Injury classifications reflect reported injury information and may not represent independently verified medical diagnoses.
- Missing, unknown, and not-applicable values represent different conditions and should not be treated as equivalent.
- Missing vehicle-specific information may be structurally appropriate for pedestrians, cyclists, and other non-motor vehicle units.
- Data quality flags identify potential issues and do not establish that the underlying source values are incorrect.
- Raw source data types are documented using official Socrata metadata. Processed data types describe the logical meaning of derived variables.
- Variables without official descriptions are explicitly identified. Exact coding definitions and measurement units are not assumed.
- The official metadata may describe the full continuously updated datasets. The row counts documented here refer specifically to the project's preserved 2024 CSV snapshots.

## 6. Sources

City of Chicago. Traffic Crashes - Crashes. Chicago Data Portal.

- Dataset: https://data.cityofchicago.org/d/85ca-t3if
- Metadata: https://data.cityofchicago.org/api/views/85ca-t3if

City of Chicago. Traffic Crashes - Vehicles. Chicago Data Portal.

- Dataset: https://data.cityofchicago.org/d/68nd-jvt3
- Metadata: https://data.cityofchicago.org/api/views/68nd-jvt3

City of Chicago. Traffic Crashes - People. Chicago Data Portal.

- Dataset: https://data.cityofchicago.org/d/u6pd-qa9d
- Metadata: https://data.cityofchicago.org/api/views/u6pd-qa9d

Project implementation references:

- [Crashes cleaning script](../clean_crashes.py)
- [Vehicles assessment script](../vehicle_assessment.py)
- [Vehicles cleaning script](../clean_vehicles.py)
- [People assessment script](../assess_people.py)
- [People cleaning script](../clean_people.py)
- [Data integration script](../integrate_data.py)
