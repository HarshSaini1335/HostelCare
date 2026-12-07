import os
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models_expanded")


def load_model(filename):
    path = os.path.join(MODEL_DIR, filename)
    return joblib.load(path)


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
    print("\n" + "=" * 60)
    print("COMPLAINT:", complaint)
    print("=" * 60)

    print("\nCATEGORY PREDICTIONS:")
    for name, model in category_models.items():
        prediction = model.predict([complaint])[0]
        print(f"{name}: {prediction}")

    print("\nPRIORITY PREDICTIONS:")
    for name, model in priority_models.items():
        prediction = model.predict([complaint])[0]
        print(f"{name}: {prediction}")


def run_multiple_tests():
    test_complaints = [
        "Hostel mein paani nahi aa raha hai",
        "Room ki electricity band hai aur fan nahi chal raha",
        "Room ki safai nahi hui hai aur dust jama hai",
        "Hostel ka Wi-Fi internet kaam nahi kar raha",
        "Bathroom ka pipe leak ho raha hai"
    ]

    print("\n========== HOSTELCARE AI MULTIPLE TESTING ==========")

    for index, complaint in enumerate(test_complaints, start=1):
        print(f"\nTEST CASE {index}")
        predict_complaint(complaint)


if __name__ == "__main__":
    run_multiple_tests()
