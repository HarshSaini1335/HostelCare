
import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.naive_bayes import MultinomialNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DATASET_PATH = os.path.join(
    BASE_DIR, "ai", "datasets", "complaints_dataset.csv"
)

MODEL_DIR = os.path.join(BASE_DIR, "ai", "models")
os.makedirs(MODEL_DIR, exist_ok=True)

# Load dataset
df = pd.read_csv(DATASET_PATH)

X = df["text"].astype(str)
y = df["priority"].astype(str)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# Define models
models = {
    "Naive Bayes": MultinomialNB(),
    "Decision Tree": DecisionTreeClassifier(
        random_state=42,
        max_depth=10
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        max_depth=15
    )
}

results = []

print("\n========== PRIORITY MODEL TRAINING ==========")

for name, classifier in models.items():

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True
        )),
        ("classifier", classifier)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(
        y_test, predictions, average="weighted", zero_division=0
    )
    recall = recall_score(
        y_test, predictions, average="weighted", zero_division=0
    )
    f1 = f1_score(
        y_test, predictions, average="weighted", zero_division=0
    )

    results.append({
        "Model": name,
        "Accuracy": round(accuracy * 100, 2),
        "Precision": round(precision * 100, 2),
        "Recall": round(recall * 100, 2),
        "F1 Score": round(f1 * 100, 2)
    })

    filename = (
        "priority_" + name.lower().replace(" ", "_") + ".pkl"
    )

    model_path = os.path.join(MODEL_DIR, filename)
    joblib.dump(pipeline, model_path)

    print(f"\n{name} Priority Model Trained Successfully!")
    print("Saved:", model_path)

# Comparison
results_df = pd.DataFrame(results)

print("\n========== PRIORITY MODEL COMPARISON ==========")
print(results_df.to_string(index=False))

report_path = os.path.join(
    MODEL_DIR, "priority_model_comparison.csv"
)

results_df.to_csv(report_path, index=False)

print("\nComparison saved:", report_path)
print("\n========== PRIORITY TRAINING COMPLETED ==========")
