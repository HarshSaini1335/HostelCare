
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
    f1_score,
    classification_report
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

print("\n========== DATASET INFORMATION ==========")
print("Total Records:", len(df))
print("Categories:", df["category"].nunique())

# Input and output
X = df["text"].astype(str)
y = df["category"].astype(str)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# Define ML models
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

print("\n========== MODEL TRAINING STARTED ==========")

for name, classifier in models.items():

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True
        )),
        ("classifier", classifier)
    ])

    # Train model
    pipeline.fit(X_train, y_train)

    # Predictions
    predictions = pipeline.predict(X_test)

    # Evaluation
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

    # Save trained model
    filename = name.lower().replace(" ", "_") + ".pkl"
    model_path = os.path.join(MODEL_DIR, filename)
    joblib.dump(pipeline, model_path)

    print(f"\n{name} trained successfully!")
    print("Saved:", model_path)

    print("\nClassification Report:")
    print(classification_report(
        y_test, predictions, zero_division=0
    ))

# Compare models
results_df = pd.DataFrame(results)

print("\n========== MODEL COMPARISON ==========")
print(results_df.to_string(index=False))

# Save comparison report
report_path = os.path.join(MODEL_DIR, "model_comparison.csv")
results_df.to_csv(report_path, index=False)

print("\nComparison report saved:", report_path)

print("\n========== TRAINING COMPLETED ==========")
