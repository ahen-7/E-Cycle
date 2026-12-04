
import csv
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

files = [
    "mobifix_training_ready.csv",
    "compcat_laptops_training_ready.csv",
]

for filename in files:
    path = DATA_DIR / filename

    print("\n" + "=" * 55)
    print("DATASET:", filename)
    print("=" * 55)

    if not path.exists():
        print("File not found!")
        continue

    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print("Total usable records:", len(rows))

    if not rows:
        continue

    descriptions = [
        (row.get("problem") or "").strip()
        for row in rows
    ]

    print("Empty descriptions:", sum(not x for x in descriptions))
    print("Average description length:",
          round(sum(len(x) for x in descriptions) / len(rows), 2))

    if "fault_type" in rows[0]:
        categories = Counter(
            (row.get("fault_type") or "").strip()
            for row in rows
        )

        print("\nFault category distribution:")

        for category, count in categories.most_common():
            print(f"{category}: {count}")

        print("\nNumber of fault categories:", len(categories))

        print("\nCategories with fewer than 10 records:")

        rare = [
            (category, count)
            for category, count in categories.items()
            if count < 10
        ]

        if rare:
            for category, count in rare:
                print(f"{category}: {count}")
        else:
            print("None")

print("\nDataset quality report completed.")
