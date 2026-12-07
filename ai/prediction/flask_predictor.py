import os
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models_expanded")


def load_model(filename):
    model_path = os.path.join(MODEL_DIR, filename)

    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found: {model_path}")

    return joblib.load(model_path)


# Load all trained models
category_models = {
    "Naive Bayes": load_model("category_naive_bayes.pkl"),
    "Decision Tree": load_model("category_decision_tree.pkl"),
    "Random Forest": load_model("category_random_forest.pkl")
}

priority_models = {
    "Naive Bayes": load_model("priority_naive_bayes.pkl"),
    "Decision Tree": load_model("priority_decision_tree.pkl"),
    "Random Forest": load_model("priority_random_forest.pkl")
}


def predict_complaint(complaint):

    complaint = complaint.strip()

    if not complaint:
        raise ValueError("Complaint cannot be empty.")

    category_predictions = {
        name: str(model.predict([complaint])[0])
        for name, model in category_models.items()
    }

    priority_predictions = {
        name: str(model.predict([complaint])[0])
        for name, model in priority_models.items()
    }

    return {
        "complaint": complaint,
        "category": category_predictions,
        "priority": priority_predictions,
        "category_agreement": (
            len(set(category_predictions.values())) == 1
        ),
        "priority_agreement": (
            len(set(priority_predictions.values())) == 1
        )
    }
