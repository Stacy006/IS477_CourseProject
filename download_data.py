import requests
import hashlib
from pathlib import Path

datasets = {
    "crashes_2024.csv": "https://uofi.box.com/shared/static/dt8oj0gwyzj5ljsrlhdo9j8slippl0k3.csv",
    "vehicles_2024.csv": "https://uofi.box.com/shared/static/wpkwspe8brchx29jo1trh02cvu8g68te.csv",
    "people_2024.csv": "https://uofi.box.com/shared/static/tly11qfpfstelltprjhsad7qq617ii7c.csv"
}

output_dir = Path(__file__).resolve().parent / "data" / "raw"
output_dir.mkdir(parents=True, exist_ok=True)

for filename, url in datasets.items():
    file_path = output_dir / filename
    temp_path = file_path.with_suffix(".part")

    print(f"\nDownloading {filename}...")

    with requests.get(url, stream=True, timeout=120) as response:
        response.raise_for_status()

        if "text/html" in response.headers.get("Content-Type", ""):
            raise ValueError(f"{filename}: Received HTML instead of CSV.")

        with open(temp_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

    temp_path.replace(file_path)

    with open(file_path, "rb") as f:
        checksum = hashlib.file_digest(f, "sha256").hexdigest()

    print(f"{filename}: Download complete!")
    print(f"SHA-256: {checksum}")