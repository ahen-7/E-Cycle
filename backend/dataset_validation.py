
import csv
from collections import defaultdict
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data" / "processed"

FILES = [
    "mobifix_training_ready.csv",
    "compcat_laptops_training_ready.csv",
]

for filename in FILES:
    path = DATA_DIR / filename
    descriptions = defaultdict(set)
    total = 0

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            problem = (row.get("problem") or "").strip().lower()
            fault = (row.get("fault_type") or "").strip()

            if problem and fault:
                descriptions[problem].add(fault)
                total += 1

    conflicts = {
        problem: labels
        for problem, labels in descriptions.items()
        if len(labels) > 1
    }

    print(f"\nDATASET: {filename}")
    print(f"Total usable records: {total}")
    print(f"Unique problem descriptions: {len(descriptions)}")
    print(f"Conflicting descriptions: {len(conflicts)}")

    for problem, labels in list(conflicts.items())[:5]:
        print(f"\nProblem: {problem[:120]}")
        print(f"Labels: {sorted(labels)}")
