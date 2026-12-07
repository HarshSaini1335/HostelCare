
import os
import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    BASE_DIR, "datasets", "complaints_dataset_expanded.csv"
)

OUTPUT_DIR = os.path.join(BASE_DIR, "models_expanded")

os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(DATASET_PATH)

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

cv = StratifiedKFold(
    n_splits=4,
    shuffle=True,
    random_state=42
)

scoring = {
    "accuracy": "accuracy",
    "precision": "precision_macro",
    "recall": "recall_macro",
    "f1": "f1_macro"
}


def evaluate_task(target):

    X = df["text"].astype(str)
    y = df[target]

    results = []

    print(f"\n========== {target.upper()} CROSS VALIDATION ==========")

    for name, classifier in models.items():

        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
            ("classifier", classifier)
        ])

        scores = cross_validate(
            pipeline,
            X,
            y,
            cv=cv,
            scoring=scoring,
            error_score="raise"
        )

        result = {
            "Model": name,
            "Accuracy": round(scores["test_accuracy"].mean() * 100, 2),
            "Precision": round(scores["test_precision"].mean() * 100, 2),
            "Recall": round(scores["test_recall"].mean() * 100, 2),
            "F1 Score": round(scores["test_f1"].mean() * 100, 2)
        }

        results.append(result)
        print(result)

    output_file = os.path.join(
        OUTPUT_DIR,
        f"{target}_cross_validation.csv"
    )

    pd.DataFrame(results).to_csv(output_file, index=False)

    print(f"Saved: {output_file}")


if __name__ == "__main__":

    evaluate_task("category")
    evaluate_task("priority")

    print("\nExpanded dataset cross-validation completed!")
