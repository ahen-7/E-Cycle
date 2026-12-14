
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path


# Locate the knowledge_base folder
BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"


def load_json(filename):
    """Load one JSON knowledge file."""
    file_path = KNOWLEDGE_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Knowledge file not found: {file_path}"
        )

    stat = file_path.stat()
    cached_data = _load_json_cached(
        str(file_path.resolve()),
        stat.st_mtime_ns,
        stat.st_size,
    )
    return deepcopy(cached_data)


@lru_cache(maxsize=32)
def _load_json_cached(file_path, modified_ns, file_size):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_knowledge_base():
    """Load all E-CYCLE recovery and tutorial knowledge."""

    knowledge = {
        "mobile_components": load_json("mobile_components.json"),
        "laptop_components": load_json("laptop_components.json"),
        "safety_rules": load_json("safety_rules.json"),
        "recovery_pathways": load_json("recovery_pathways.json"),
        "fault_knowledge": load_json("fault_knowledge.json"),
        "fault_explanations": load_json("fault_explanations.json"),

        # Feature 3: Tutorial knowledge
        "mobile_tutorials": load_json("mobile_tutorials.json"),
        "laptop_tutorials": load_json("laptop_tutorials.json")
    }

    return knowledge


def load_repair_tutorials():
    """Load problem-specific Feature 3 repair guidance."""
    return load_json("repair_tutorials.json")


if __name__ == "__main__":
    knowledge = load_knowledge_base()

    print("E-CYCLE Knowledge Base loaded successfully!")

    for name, data in knowledge.items():
        print(f"{name}: loaded")
