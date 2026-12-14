
import csv
import logging
import threading
import time
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity


# Dataset locations
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

DATASETS = {
    "mobile": DATA_DIR / "mobifix_training_ready.csv",
    "laptop": DATA_DIR / "compcat_laptops_training_ready.csv"
}


# Cache trained models to avoid training repeatedly
MODEL_CACHE = {}
_MODEL_CACHE_LOCK = threading.Lock()
logger = logging.getLogger(__name__)

# Held-out best-match values on the current corpora place the lower tail
# around 0.18-0.20 and the median around 0.43-0.46.
WEAK_SIMILARITY_THRESHOLD = 0.20
USEFUL_SIMILARITY_THRESHOLD = 0.45


def load_records(device_type):

    file_path = DATASETS[device_type]

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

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

    if not records:
        raise ValueError(
            f"No usable training records for {device_type}"
        )

    return records


def train_model(device_type):
    started = time.perf_counter()
    with _MODEL_CACHE_LOCK:
        if device_type in MODEL_CACHE:
            logger.info(
                "Assessment model cache hit device_type=%s elapsed_ms=%.2f",
                device_type,
                (time.perf_counter() - started) * 1000,
            )
            return MODEL_CACHE[device_type]

        records = load_records(device_type)
        descriptions = [
            record["problem"] for record in records
        ]
        labels = [
            record["fault_type"] for record in records
        ]

        if len(set(labels)) < 2:
            raise ValueError(
                "At least two fault categories are required."
            )

        # Use the same TF-IDF configuration as evaluation
        vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True
        )
        training_vectors = vectorizer.fit_transform(
            descriptions
        )

        # Primary classification model
        model = LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )
        model.fit(training_vectors, labels)

        trained_data = {
            "model": model,
            "vectorizer": vectorizer,
            "training_vectors": training_vectors,
            "records": records
        }
        MODEL_CACHE[device_type] = trained_data

    logger.info(
        "Assessment model trained device_type=%s records=%d elapsed_ms=%.2f",
        device_type,
        len(records),
        (time.perf_counter() - started) * 1000,
    )
    return trained_data


def predict_fault(device_type, symptoms, top_k=3):

    device_type = device_type.lower().strip()

    if device_type not in DATASETS:
        raise ValueError(
            "Device type must be mobile or laptop."
        )

    if not symptoms or not symptoms.strip():
        raise ValueError(
            "Please provide a symptom description."
        )

    trained_data = train_model(device_type)

    model = trained_data["model"]
    vectorizer = trained_data["vectorizer"]
    training_vectors = trained_data["training_vectors"]
    records = trained_data["records"]

    prediction_started = time.perf_counter()
    # Convert user symptoms into TF-IDF features
    query_vector = vectorizer.transform([symptoms])

    # Primary fault prediction
    predicted_category = model.predict(
        query_vector
    )[0]

    # Alternative category rankings
    category_scores = model.predict_proba(
        query_vector
    )[0]

    ranked_categories = sorted(
        zip(model.classes_, category_scores),
        key=lambda item: item[1],
        reverse=True
    )

    alternative_categories = [
        {
            "category": str(category),
            "classifier_score": round(float(score), 4)
        }
        for category, score in ranked_categories[:top_k]
    ]
    prediction_elapsed = time.perf_counter() - prediction_started

    # Retrieve similar historical cases
    similarity_started = time.perf_counter()
    similarities = cosine_similarity(
        query_vector,
        training_vectors
    )[0]

    ranked_indices = sorted(
        range(len(similarities)),
        key=lambda index: float(similarities[index]),
        reverse=True
    )

    similar_cases = []

    for index in ranked_indices:

        similarity_score = float(similarities[index])

        # Do not present zero-similarity records as evidence
        if similarity_score <= 0:
            break

        record = records[index]

        similar_cases.append({
            "problem": record["problem"],
            "fault_category": record["fault_type"],
            "similarity_score": round(
                similarity_score, 4
            )
        })

        if len(similar_cases) >= top_k:
            break

    evidence_status = (
        "similar_cases_found"
        if similar_cases
        else "no_textual_match"
    )
    best_similarity = max(
        (case["similarity_score"] for case in similar_cases),
        default=0,
    )
    if best_similarity < WEAK_SIMILARITY_THRESHOLD:
        evidence_status = "limited_evidence"
        evidence_strength = "weak"
    elif best_similarity < USEFUL_SIMILARITY_THRESHOLD:
        evidence_strength = "moderate"
    else:
        evidence_strength = "useful"
    similarity_elapsed = time.perf_counter() - similarity_started

    logger.info(
        "Assessment inference timing device_type=%s prediction_ms=%.2f similarity_retrieval_ms=%.2f",
        device_type,
        prediction_elapsed * 1000,
        similarity_elapsed * 1000,
    )

    return {
        "device_type": device_type,
        "reported_symptoms": symptoms,
        "predicted_fault_category": str(predicted_category),
        "alternative_categories": alternative_categories,
        "similar_cases": similar_cases,
        "evidence_status": evidence_status,
        "evidence_strength": evidence_strength,
        "training_records": len(records),
        "score_note": (
            "Classifier scores are not calibrated diagnostic "
            "confidence probabilities. Similarity scores measure "
            "textual similarity, not fault certainty."
        )
    }


if __name__ == "__main__":

    test_cases = [
        (
            "laptop",
            "My laptop is running very slowly"
        ),
        (
            "mobile",
            "My phone battery is draining quickly"
        )
    ]

    for device, symptoms in test_cases:

        result = predict_fault(device, symptoms)

        print("\n" + "=" * 50)
        print("E-CYCLE ML PREDICTION TEST")
        print("=" * 50)

        print("Device:", result["device_type"])
        print("Symptoms:", result["reported_symptoms"])

        print(
            "Predicted category:",
            result["predicted_fault_category"]
        )

        print("\nAlternative categories:")

        for category in result["alternative_categories"]:
            print(category)

        print("\nSimilar historical cases:")

        for case in result["similar_cases"]:
            print(case)

        print("\nEvidence status:", result["evidence_status"])
        print("Training records:", result["training_records"])
        print("Note:", result["score_note"])
