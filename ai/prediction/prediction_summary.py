import os
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models_expanded")
DATASET_DIR = os.path.join(BASE_DIR, "datasets")


def load_model(filename):
    return joblib.load(os.path.join(MODEL_DIR, filename))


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


test_complaints = [
    "Hostel mein paani nahi aa raha hai",
    "Room ki electricity band hai aur fan nahi chal raha",
    "Room ki safai nahi hui hai aur dust jama hai",
    "Hostel ka Wi-Fi internet kaam nahi kar raha",
    "Bathroom ka pipe leak ho raha hai"
]


results = []

for index, complaint in enumerate(test_complaints, start=1):

    category_predictions = {
        name: model.predict([complaint])[0]
        for name, model in category_models.items()
    }

    priority_predictions = {
        name: model.predict([complaint])[0]
        for name, model in priority_models.items()
    }

    category_agreement = (
        len(set(category_predictions.values())) == 1
    )

    priority_agreement = (
        len(set(priority_predictions.values())) == 1
    )

    results.append({
        "Test Case": index,
        "Complaint": complaint,
        "NB Category": category_predictions["Naive Bayes"],
        "DT Category": category_predictions["Decision Tree"],
        "RF Category": category_predictions["Random Forest"],
        "Category Agreement": category_agreement,
        "NB Priority": priority_predictions["Naive Bayes"],
        "DT Priority": priority_predictions["Decision Tree"],
        "RF Priority": priority_predictions["Random Forest"],
        "Priority Agreement": priority_agreement
    })


df = pd.DataFrame(results)

output_path = os.path.join(
    DATASET_DIR,
    "prediction_summary.csv"
)

df.to_csv(output_path, index=False)

print("\n========== PREDICTION SUMMARY REPORT ==========")
print(df.to_string(index=False))

print("\nTotal Test Cases:", len(df))
print("Category Agreement:", df["Category Agreement"].sum(), "/", len(df))
print("Priority Agreement:", df["Priority Agreement"].sum(), "/", len(df))
print("\nReport saved:", output_path)
