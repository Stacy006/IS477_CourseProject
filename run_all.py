"""Run the Chicago traffic data curation and analysis workflow."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-download", action="store_true",
                        help="Reuse raw snapshots already downloaded to data/raw.")
    parser.add_argument("--curation-only", action="store_true",
                        help="Test acquisition through post-integration assessment only.")
    parser.add_argument("--analysis-script", default="analyze_data.py",
                        help="Relative path to the final analysis entry point.")
    args = parser.parse_args()

    stages = [] if args.skip_download else ["download_data.py"]
    stages += [
        "check_crashes.py",
        "assess_crashes.py",
        "vehicle_assessment.py",
        "assess_people.py",
        "clean_crashes.py",
        "clean_vehicles.py",
        "clean_people.py",
        "integrate_data.py",
        "assess_integration.py",
    ]
    if not args.curation_only:
        stages.append(args.analysis_script)

    for script in stages:
        if not (ROOT / script).is_file():
            parser.error(f"Required workflow script not found: {script}")

    if args.skip_download:
        for name in ("crashes", "vehicles", "people"):
            if not (ROOT / "data" / "raw" / f"{name}_2024.csv").is_file():
                parser.error(f"Missing raw {name} snapshot; run without --skip-download.")

    for number, script in enumerate(stages, 1):
        print(f"\n[{number}/{len(stages)}] Running {script}", flush=True)
        try:
            subprocess.run([sys.executable, script], cwd=ROOT, check=True)
        except subprocess.CalledProcessError as exc:
            print(f"Workflow stopped: {script} failed (exit {exc.returncode}).", file=sys.stderr)
            return 1

    print("\nCuration workflow completed successfully." if args.curation_only
          else "\nFull workflow completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
