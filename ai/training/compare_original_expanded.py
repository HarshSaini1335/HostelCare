
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ORIGINAL_DIR = os.path.join(BASE_DIR, "models")
EXPANDED_DIR = os.path.join(BASE_DIR, "models_expanded")


def load_report(path, dataset_name, task_name, evaluation):
    df = pd.read_csv(path)

    df["Dataset"] = dataset_name

    if task_name is not None:
        df["Task"] = task_name

    df["Evaluation"] = evaluation

    return df


# Original and Expanded Train-Test reports
reports = [
    load_report(
        os.path.join(ORIGINAL_DIR, "model_comparison.csv"),
        "Original (48 records)", "Category", "Train-Test"
    ),

    load_report(
        os.path.join(ORIGINAL_DIR, "priority_model_comparison.csv"),
        "Original (48 records)", "Priority", "Train-Test"
    ),

    load_report(
        os.path.join(EXPANDED_DIR, "category_comparison.csv"),
        "Expanded (105 records)", "Category", "Train-Test"
    ),

    load_report(
        os.path.join(EXPANDED_DIR, "priority_comparison.csv"),
        "Expanded (105 records)", "Priority", "Train-Test"
    )
]


# Original 4-Fold Cross-Validation
original_cv_path = os.path.join(
    ORIGINAL_DIR, "cross_validation_results.csv"
)

original_cv = pd.read_csv(original_cv_path)

original_cv["Dataset"] = "Original (48 records)"
original_cv["Task"] = original_cv["Task"].replace({
    "category": "Category",
    "priority": "Priority"
})
original_cv["Evaluation"] = "4-Fold CV"

reports.append(original_cv)


# Expanded 4-Fold Cross-Validation
reports.extend([
    load_report(
        os.path.join(EXPANDED_DIR, "category_cross_validation.csv"),
        "Expanded (105 records)", "Category", "4-Fold CV"
    ),

    load_report(
        os.path.join(EXPANDED_DIR, "priority_cross_validation.csv"),
        "Expanded (105 records)", "Priority", "4-Fold CV"
    )
])


# Combine all reports
final_report = pd.concat(reports, ignore_index=True)

# Save combined comparison
output_path = os.path.join(
    EXPANDED_DIR,
    "original_vs_expanded_comparison.csv"
)

final_report.to_csv(output_path, index=False)


print("\n========== ORIGINAL VS EXPANDED COMPARISON ==========")
print(final_report.to_string(index=False))

print("\nTotal Comparison Records:", len(final_report))
print("Comparison report saved:", output_path)
