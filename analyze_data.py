"""Generate the two planned person-level comparisons from the integrated snapshot."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter

from assess_people import INJURIES

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "data/integrated/people_crashes_vehicles_2024.csv"
OUTPUT = ROOT / "results/analysis"
ROAD = {"PEDESTRIAN": "Pedestrians", "BICYCLE": "Cyclists",
        "DRIVER": "Drivers", "PASSENGER": "Passengers"}
VEHICLE = {"PASSENGER_CAR": "Passenger car", "SUV": "SUV"}
SEVERITY = {"NONINCAPACITATING": "Nonincapacitating",
            "REPORTED_NOT_EVIDENT": "Reported, not evident",
            "INCAPACITATING": "Incapacitating", "FATAL": "Fatal"}


def injury_summary(frame, field, groups):
    counts = frame.groupby(field)["injured"].agg(
        total="size", known="count", injured="sum"
    ).reindex(groups, fill_value=0).astype(int)
    counts["missing_or_unknown"] = counts.total - counts.known
    counts["injury_pct"] = 100 * counts.injured / counts.known.replace(0, float("nan"))
    return counts


def finish_chart(fig, ax, title, xlabel, path):
    ax.set_title(title, loc="left", fontweight="bold", fontsize=15, pad=14)
    ax.set_xlabel(xlabel, labelpad=10)
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#dddddd", linewidth=0.7)
    ax.invert_yaxis()
    fig.savefig(OUTPUT / path, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def proportion_chart(counts, labels, title, filename):
    fig, ax = plt.subplots(figsize=(8, 1.5 + 0.57 * len(labels)), layout="constrained")
    bars = ax.barh(list(labels.values()), counts.injury_pct, height=0.55, color="#286680")
    values = ["No known outcomes" if pd.isna(p) else f"{p:.2f}%" for p in counts.injury_pct]
    ax.bar_label(bars, labels=values, padding=5)
    limit = counts.injury_pct.max()
    ax.set_xlim(0, min(100, max(10, limit * 1.22)) if pd.notna(limit) else 100)
    finish_chart(fig, ax, title, "Percent of people with a known injury classification", filename)


def main():
    frame = pd.read_csv(INPUT, usecols=["person_id", "road_user_group", "rq2_vehicle_group",
                                       "injured", "injury_known", "injury_severity"],
                        dtype={"person_id": "string", "injured": "boolean", "injury_known": "boolean"})
    if frame.person_id.isna().any() or not frame.person_id.is_unique:
        raise ValueError("Expected one identified person per row.")
    if frame.injury_known.isna().any() or not frame.injury_known.eq(frame.injured.notna()).all():
        raise ValueError("Known classifications and nonmissing injury flags must agree.")
    injured = frame[frame.injured.fillna(False)]
    if not injured.injury_severity.isin(INJURIES.values()).all():
        raise ValueError("An injured person has an unrecognized severity.")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    road = injury_summary(frame, "road_user_group", ROAD)
    vehicle = injury_summary(frame, "rq2_vehicle_group", VEHICLE)
    road.to_csv(OUTPUT / "road_user_injury.csv", float_format="%.6f")
    vehicle.to_csv(OUTPUT / "occupant_injury.csv", float_format="%.6f")

    severity = pd.crosstab(injured.road_user_group, injured.injury_severity).reindex(
        index=list(ROAD), columns=list(SEVERITY), fill_value=0)
    if not severity.sum(axis=1).eq(road.injured).all():
        raise ValueError("Severity counts do not reconcile with injured group totals.")
    shares = severity.div(road.injured.replace(0, float("nan")), axis=0) * 100
    detail = severity.stack().rename("people").to_frame()
    detail["injured_in_group"] = detail.index.get_level_values(0).map(road.injured)
    detail["pct_of_injured"] = shares.stack()
    detail.to_csv(OUTPUT / "road_user_severity.csv", float_format="%.6f")

    # Each partition independently accounts for every integrated person.
    audit = []
    for field in ("road_user_group", "rq2_vehicle_group"):
        counts = frame[field].value_counts(dropna=False).rename("people").rename_axis("category")
        audit.append(counts.reset_index().assign(partition=field))
    pd.concat(audit)[["partition", "category", "people"]].to_csv(OUTPUT / "cohort_counts.csv", index=False)

    proportion_chart(road, ROAD, "Injury among people in recorded Chicago crashes, 2024",
                     "road_user_injury.png")
    proportion_chart(vehicle, VEHICLE, "Injury among linked drivers and passengers, 2024",
                     "occupant_injury.png")
    fig, ax = plt.subplots(figsize=(8.5, 3.8), layout="constrained")
    left = pd.Series(0.0, index=shares.index)
    for (key, label), color in zip(SEVERITY.items(), ["#226578", "#9bd2cb", "#d88932", "#8b3654"]):
        ax.barh(list(ROAD.values()), shares[key], left=left, label=label, color=color, height=0.55)
        left += shares[key]
    ax.set_xlim(0, 100)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.27), ncol=2, frameon=False)
    finish_chart(fig, ax, "Severity among injured road users in Chicago, 2024",
                 "Percent of injured people within each group", "road_user_severity.png")
    print(f"Analyzed {len(frame):,} people. Tables and figures saved in results/analysis/.")


if __name__ == "__main__":
    main()
