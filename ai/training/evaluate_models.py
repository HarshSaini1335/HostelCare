import os
import sys
import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

DATASET_PATH = os.path.join(
    BASE_DIR, "ai", "datasets", "complaints_dataset.csv"
)

OUTPUT_PATH = os.path.join(
    BASE_DIR, "ai", "models", "cross_validation_results.csv"
)

df = pd.read_csv(DATASET_PATH)

X = df["text"].astype(str)
targets = {
    "Category": df["category"],
    "Priority": df["priority"]
}

models = {
    "Naive Bayes": MultinomialNB(),
    "Decision Tree": DecisionTreeClassifier(
        random_state=42, class_weight="balanced"
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    )
}

cv = StratifiedKFold(
    n_splits=4,
    shuffle=True,
    random_state=42
)

results = []

for task, y in targets.items():
    print(f"\n========== {task} EVALUATION ==========")

    for model_name, model in models.items():
        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
            ("classifier", model)
        ])

        scores = cross_validate(
            pipeline,
            X,
            y,
            cv=cv,
            scoring=["accuracy", "precision_macro",
                     "recall_macro", "f1_macro"]
        )

        result = {
            "Task": task,
            "Model": model_name,
            "Accuracy": round(scores["test_accuracy"].mean() * 100, 2),
            "Precision": round(scores["test_precision_macro"].mean() * 100, 2),
            "Recall": round(scores["test_recall_macro"].mean() * 100, 2),
            "F1 Score": round(scores["test_f1_macro"].mean() * 100, 2)
        }

        results.append(result)
        print(result)

os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

pd.DataFrame(results).to_csv(OUTPUT_PATH, index=False)

print("\nEvaluation completed successfully!")
print("Results saved at:", OUTPUT_PATH)
