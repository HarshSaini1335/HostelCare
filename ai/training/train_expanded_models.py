import os
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)
import joblib

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

DATASET_PATH = os.path.join(
    BASE_DIR, "ai", "datasets", "complaints_dataset_expanded.csv"
)

MODEL_DIR = os.path.join(
    BASE_DIR, "ai", "models_expanded"
)

os.makedirs(MODEL_DIR, exist_ok=True)

df = pd.read_csv(DATASET_PATH)

X = df["text"].astype(str)

targets = {
    "category": df["category"],
    "priority": df["priority"]
}

models = {
    "naive_bayes": MultinomialNB(),

    "decision_tree": DecisionTreeClassifier(
        random_state=42,
        class_weight="balanced"
    ),

    "random_forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    )
}

for task, y in targets.items():

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    results = []

    print(f"\n========== {task.upper()} TRAINING ==========")

    for model_name, model in models.items():

        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
            ("classifier", model)
        ])

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        result = {
            "Model": model_name,
            "Accuracy": round(
                accuracy_score(y_test, predictions) * 100, 2
            ),
            "Precision": round(
                precision_score(
                    y_test, predictions,
                    average="macro", zero_division=0
                ) * 100, 2
            ),
            "Recall": round(
                recall_score(
                    y_test, predictions,
                    average="macro", zero_division=0
                ) * 100, 2
            ),
            "F1 Score": round(
                f1_score(
                    y_test, predictions,
                    average="macro", zero_division=0
                ) * 100, 2
            )
        }

        results.append(result)

        model_path = os.path.join(
            MODEL_DIR, f"{task}_{model_name}.pkl"
        )

        joblib.dump(pipeline, model_path)

        print(result)

    comparison = pd.DataFrame(results)

    comparison_path = os.path.join(
        MODEL_DIR, f"{task}_comparison.csv"
    )

    comparison.to_csv(comparison_path, index=False)

print("\nExpanded model training completed!")
print("New models saved in:", MODEL_DIR)
