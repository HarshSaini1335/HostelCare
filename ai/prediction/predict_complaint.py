
import os
import joblib

# Project paths
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

MODEL_DIR = os.path.join(BASE_DIR, "ai", "models")

# Model files
CATEGORY_MODELS = {
    "Naive Bayes": "naive_bayes.pkl",
    "Decision Tree": "decision_tree.pkl",
    "Random Forest": "random_forest.pkl"
}

PRIORITY_MODELS = {
    "Naive Bayes": "priority_naive_bayes.pkl",
    "Decision Tree": "priority_decision_tree.pkl",
    "Random Forest": "priority_random_forest.pkl"
}


def load_models(model_files):
    loaded = {}

    for name, filename in model_files.items():
        path = os.path.join(MODEL_DIR, filename)

        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Model file not found: {path}"
            )

        loaded[name] = joblib.load(path)

    return loaded


def predict_complaint(complaint_text):

    complaint_text = complaint_text.strip()

    if not complaint_text:
        raise ValueError("Complaint text cannot be empty.")

    category_models = load_models(CATEGORY_MODELS)
    priority_models = load_models(PRIORITY_MODELS)

    category_results = {}
    priority_results = {}

    # Category predictions
    for name, model in category_models.items():
        category_results[name] = model.predict(
            [complaint_text]
        )[0]

    # Priority predictions
    for name, model in priority_models.items():
        priority_results[name] = model.predict(
            [complaint_text]
        )[0]

    # Majority voting
    category_prediction = max(
        set(category_results.values()),
        key=list(category_results.values()).count
    )

    priority_prediction = max(
        set(priority_results.values()),
        key=list(priority_results.values()).count
    )

    return {
        "category": category_prediction,
        "priority": priority_prediction,
        "category_models": category_results,
        "priority_models": priority_results
    }


if __name__ == "__main__":

    print("\n========== HOSTELCARE AI PREDICTION ==========")

    complaint = input("\nEnter Complaint: ")

    try:
        result = predict_complaint(complaint)

        print("\n========== CATEGORY PREDICTIONS ==========")

        for model, prediction in result["category_models"].items():
            print(f"{model}: {prediction}")

        print("\n========== PRIORITY PREDICTIONS ==========")

        for model, prediction in result["priority_models"].items():
            print(f"{model}: {prediction}")

        print("\n========== FINAL PREDICTION ==========")
        print("Predicted Category:", result["category"])
        print("Predicted Priority:", result["priority"])

    except Exception as error:
        print("\nPrediction Error:", error)
