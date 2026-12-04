
import csv
from pathlib import Path
from collections import Counter
import re
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    classification_report,
    confusion_matrix
)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity


# Project dataset location
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data" / "processed"

DATASETS = {
    "Mobile": DATA_DIR / "mobifix_training_ready.csv",
    "Laptop": DATA_DIR / "compcat_laptops_training_ready.csv"
}

print("E-CYCLE MODEL EVALUATION")
print("========================")
print("Dataset paths configured successfully.")

def load_dataset(file_path):
    records = []

    with file_path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            problem = (row.get("problem") or "").strip()
            fault = (row.get("fault_type") or "").strip()

            if problem and fault:
                records.append({
                    "problem": problem,
                    "fault_type": fault
                })

    return records


def inspect_dataset(name, file_path):
    records = load_dataset(file_path)

    descriptions = [record["problem"].lower() for record in records]
    categories = [record["fault_type"] for record in records]

    print(f"\n{name} DATASET")
    print("------------------------")
    print("Total records:", len(records))
    print("Unique descriptions:", len(set(descriptions)))
    print("Fault categories:", len(set(categories)))

    print("\nCategory distribution:")
    for category, count in Counter(categories).most_common():
        print(f"{category}: {count}")

    return records

def normalize_description(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())

def check_cross_dataset_overlap(mobile_records, laptop_records):
    mobile_map = {}
    laptop_map = {}

    for row in mobile_records:
        description = normalize_description(row["problem"])
        mobile_map.setdefault(description, set()).add(row["fault_type"])

    for row in laptop_records:
        description = normalize_description(row["problem"])
        laptop_map.setdefault(description, set()).add(row["fault_type"])

    overlap = set(mobile_map).intersection(laptop_map)

    same_labels = []
    different_labels = []

    for description in sorted(overlap):
        mobile_labels = mobile_map[description]
        laptop_labels = laptop_map[description]

        if mobile_labels == laptop_labels:
            same_labels.append(description)
        else:
            different_labels.append(
                (description, mobile_labels, laptop_labels)
            )

    print("\nCROSS-DATASET OVERLAP ANALYSIS")
    print("------------------------")
    print("Total overlapping descriptions:", len(overlap))
    print("Same labels:", len(same_labels))
    print("Different labels:", len(different_labels))

    print("\nExamples with different labels:")
    for description, mobile_labels, laptop_labels in different_labels[:10]:
        print("\nDescription:", description)
        print("Mobile labels:", sorted(mobile_labels))
        print("Laptop labels:", sorted(laptop_labels))

def evaluate_model(name, records):
    print(f"\n{'=' * 50}")
    print(f"{name.upper()} MODEL EVALUATION")
    print("=" * 50)

    descriptions = [row["problem"] for row in records]
    labels = [row["fault_type"] for row in records]

    label_counts = Counter(labels)

    # Only evaluate categories with at least 2 records.
    eligible_indices = [
        i for i, label in enumerate(labels)
        if label_counts[label] >= 2
    ]

    descriptions = [descriptions[i] for i in eligible_indices]
    labels = [labels[i] for i in eligible_indices]

    print("Total usable records:", len(descriptions))
    print("Categories:", len(set(labels)))

    if len(set(labels)) < 2:
        print("Not enough categories for model evaluation.")
        return

    # Use the same stratified split for both approaches.
    try:
        X_train, X_test, y_train, y_test = train_test_split(
            descriptions,
            labels,
            test_size=0.2,
            random_state=42,
            stratify=labels
        )
    except ValueError as error:
        print("Cannot create a reliable stratified split:", error)
        return

    vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=1,
        sublinear_tf=True
    )

    X_train_vectors = vectorizer.fit_transform(X_train)
    X_test_vectors = vectorizer.transform(X_test)

    # APPROACH 1: Logistic Regression classifier
    model = LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    )

    model.fit(X_train_vectors, y_train)
    predictions = model.predict(X_test_vectors)

    print("\n--- APPROACH 1: LOGISTIC REGRESSION ---")
    print("Accuracy:", round(accuracy_score(y_test, predictions), 4))

    print("\nClassification report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    # APPROACH 2: TF-IDF + COSINE SIMILARITY RETRIEVAL
    similarities = cosine_similarity(
        X_test_vectors,
        X_train_vectors
    )

    nearest_indices = similarities.argmax(axis=1)

    retrieval_predictions = [
        y_train[index] for index in nearest_indices
    ]

    best_similarity_scores = similarities.max(axis=1)

    print("\n--- APPROACH 2: COSINE SIMILARITY RETRIEVAL ---")
    print(
        "Accuracy:",
        round(accuracy_score(y_test, retrieval_predictions), 4)
    )

    print("\nClassification report:")
    print(classification_report(
        y_test,
        retrieval_predictions,
        zero_division=0
    ))

    print(
        "\nAverage best similarity score:",
        round(float(best_similarity_scores.mean()), 4)
    )

    print(
        "Lowest best similarity score:",
        round(float(best_similarity_scores.min()), 4)
    )
    # Check whether the correct category appears
    # among the 3 most similar training examples.
    top_k = min(3, len(y_train))
    top_indices = similarities.argsort(axis=1)[:, -top_k:]
    top_3_hits = 0
    for i, indices in enumerate(top_indices):
        retrieved_labels = {
        y_train[index] for index in indices
    }

        if y_test[i] in retrieved_labels:
            top_3_hits += 1

    top_3_hit_rate = top_3_hits / len(y_test)

    print(
    "\nTop-3 retrieval label coverage:",
    round(top_3_hit_rate, 4)
    )

def run_cross_validation(name, records):
    print(f"\n{'=' * 50}")
    print(f"{name.upper()} CROSS-VALIDATION")
    print("=" * 50)

    descriptions = [row["problem"] for row in records]
    labels = [row["fault_type"] for row in records]

    label_counts = Counter(labels)

    # Keep categories with at least 5 records for 5-fold evaluation.
    eligible_indices = [
        i for i, label in enumerate(labels)
        if label_counts[label] >= 5
    ]

    descriptions = [descriptions[i] for i in eligible_indices]
    labels = [labels[i] for i in eligible_indices]

    print("Records evaluated:", len(descriptions))
    print("Categories evaluated:", len(set(labels)))

    if len(set(labels)) < 2:
        print("Not enough categories for cross-validation.")
        return

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=1,
        sublinear_tf=True
    )

    model = LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    )

    from sklearn.pipeline import Pipeline

    pipeline = Pipeline([
        ("tfidf", vectorizer),
        ("classifier", model)
    ])

    results = cross_validate(
        pipeline,
        descriptions,
        labels,
        cv=cv,
        scoring={
            "accuracy": "accuracy",
            "macro_f1": "f1_macro"
        },
        n_jobs=1
    )

    print("\nFIVE-FOLD RESULTS")
    print("Accuracy per fold:", results["test_accuracy"].round(4))
    print("Macro F1 per fold:", results["test_macro_f1"].round(4))

    print(
        "\nAverage accuracy:",
        round(results["test_accuracy"].mean(), 4)
    )

    print(
        "Average macro F1:",
        round(results["test_macro_f1"].mean(), 4)
    )

    print(
        "Accuracy standard deviation:",
        round(results["test_accuracy"].std(), 4)
    )

    print(
        "Macro F1 standard deviation:",
        round(results["test_macro_f1"].std(), 4)
    )

if __name__ == "__main__":
    mobile_records = load_dataset(DATASETS["Mobile"])
    laptop_records = load_dataset(DATASETS["Laptop"])

    check_cross_dataset_overlap(mobile_records, laptop_records)

    evaluate_model("Mobile", mobile_records)
    evaluate_model("Laptop", laptop_records)
    run_cross_validation("Mobile", mobile_records)
    run_cross_validation("Laptop", laptop_records)
