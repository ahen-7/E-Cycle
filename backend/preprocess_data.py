
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

datasets = {
    "mobifix": RAW_DIR / "mobifix.csv",
    "compcat_laptops": RAW_DIR / "compcat_laptops.csv",
}

for name, file_path in datasets.items():
    print(f"\nProcessing: {name}")

    if not file_path.exists():
        print(f"ERROR: File not found: {file_path}")
        continue

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            print("ERROR: CSV has no column headers.")
            continue

        headers = [h.strip().lower() for h in reader.fieldnames]
        rows = []

        for original_row in reader:
            row = {
                key.strip().lower(): value
                for key, value in original_row.items()
                if key is not None
            }
            rows.append(row)

    print("Original rows:", len(rows))
    print("Columns:", headers)

    if "problem" not in headers:
        print("WARNING: 'problem' column not found.")
        continue

    cleaned_rows = []
    seen_problems = set()

    for row in rows:
        problem = (row.get("problem") or "").strip()

        if not problem:
            continue

        duplicate_key = problem.lower()

        if duplicate_key in seen_problems:
            continue

        seen_problems.add(duplicate_key)
        row["problem"] = problem
        cleaned_rows.append(row)

    training_rows = []

    for row in cleaned_rows:
        fault = (row.get("fault_type") or "").strip()

        if "fault_type" not in headers or fault.lower() != "unknown":
            training_rows.append(row)

    for suffix, output_rows in [
        ("cleaned", cleaned_rows),
        ("training_ready", training_rows),
    ]:
        output_path = PROCESSED_DIR / f"{name}_{suffix}.csv"

        with open(output_path, "w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=headers)
            writer.writeheader()
            writer.writerows(output_rows)

    print("Rows after cleaning:", len(cleaned_rows))
    print("Rows ready for training:", len(training_rows))

print("\nPreprocessing finished.")
