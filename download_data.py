"""Retrieve the fixed Box snapshots used for the final report."""
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile

import requests

# SHA-256 of each preserved Box export used in the validated final analysis.
SNAPSHOTS = {
    "crashes_2024.csv": (
        "https://uofi.box.com/shared/static/dt8oj0gwyzj5ljsrlhdo9j8slippl0k3.csv",
        "433bfe788082d50b0ba664c097500e441b800cf7d178ca02dcbd887ef3ec4ed8",
    ),
    "vehicles_2024.csv": (
        "https://uofi.box.com/shared/static/wpkwspe8brchx29jo1trh02cvu8g68te.csv",
        "3e68baa2478f88851b465a38b5c1062351ab5a7990dabe08b7c29d0d032be6e7",
    ),
    "people_2024.csv": (
        "https://uofi.box.com/shared/static/tly11qfpfstelltprjhsad7qq617ii7c.csv",
        "5c740ce9afcd95d4b3658567d13e0eed79fcda2fcc5afba5fd7deac03dd0c637",
    ),
}


def verify_snapshot(path, filename):
    with path.open("rb") as source:
        checksum = hashlib.file_digest(source, "sha256").hexdigest()
    expected = SNAPSHOTS[filename][1]
    if checksum != expected:
        raise ValueError(f"{filename}: SHA-256 mismatch. Expected {expected}, got {checksum}.")
    return checksum


def download_snapshot(folder, filename, url):
    with NamedTemporaryFile(dir=folder, suffix=".part", delete=False) as part:
        temporary = Path(part.name)
    try:
        with requests.get(url, stream=True, timeout=120) as response:
            response.raise_for_status()
            with temporary.open("wb") as out:
                for chunk in response.iter_content(chunk_size=65536):
                    out.write(chunk)
        checksum = verify_snapshot(temporary, filename)
        temporary.replace(folder / filename)
        print(f"{filename}: verified SHA-256 {checksum}")
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent / "data" / "raw"
    folder.mkdir(parents=True, exist_ok=True)
    for filename, (url, _) in SNAPSHOTS.items():
        download_snapshot(folder, filename, url)
