import os
import sys
import pandas as pd
import mysql.connector

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

sys.path.insert(0, BASE_DIR)

from config import DB_CONFIG

AI_DIR = os.path.join(BASE_DIR, "ai")
DATASET_DIR = os.path.join(AI_DIR, "datasets")
ORIGINAL_MODEL_DIR = os.path.join(AI_DIR, "models")
EXPANDED_MODEL_DIR = os.path.join(AI_DIR, "models_expanded")


def get_database_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_complaint_analytics():

    db = get_database_connection()
    cursor = db.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT COUNT(*) AS total FROM complaints"
        )
        total = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT cc.category_name AS category,
                   COUNT(c.complaint_id) AS total
            FROM complaints c
            JOIN complaint_categories cc
                ON c.category_id = cc.category_id
            GROUP BY cc.category_name
            ORDER BY total DESC
        """)
        categories = cursor.fetchall()

        cursor.execute("""
            SELECT priority, COUNT(*) AS total
            FROM complaints
            GROUP BY priority
            ORDER BY total DESC
        """)
        priorities = cursor.fetchall()

        cursor.execute("""
            SELECT status, COUNT(*) AS total
            FROM complaints
            GROUP BY status
            ORDER BY total DESC
        """)
        statuses = cursor.fetchall()

        return {
            "total_complaints": total,
            "categories": categories,
            "priorities": priorities,
            "statuses": statuses
        }

    finally:
        cursor.close()
        db.close()


def read_csv_report(path):

    if not os.path.exists(path):
        return []

    return pd.read_csv(path).to_dict(orient="records")


def get_model_comparison():

    return {
        "original_category": read_csv_report(
            os.path.join(
                ORIGINAL_MODEL_DIR,
                "model_comparison.csv"
            )
        ),

        "original_priority": read_csv_report(
            os.path.join(
                ORIGINAL_MODEL_DIR,
                "priority_model_comparison.csv"
            )
        ),

        "expanded_category": read_csv_report(
            os.path.join(
                EXPANDED_MODEL_DIR,
                "category_comparison.csv"
            )
        ),

        "expanded_priority": read_csv_report(
            os.path.join(
                EXPANDED_MODEL_DIR,
                "priority_comparison.csv"
            )
        )
    }


def get_cross_validation_results():

    return {
        "original": read_csv_report(
            os.path.join(
                ORIGINAL_MODEL_DIR,
                "cross_validation_results.csv"
            )
        ),

        "expanded_category": read_csv_report(
            os.path.join(
                EXPANDED_MODEL_DIR,
                "category_cross_validation.csv"
            )
        ),

        "expanded_priority": read_csv_report(
            os.path.join(
                EXPANDED_MODEL_DIR,
                "priority_cross_validation.csv"
            )
        )
    }


def get_prediction_summary():

    path = os.path.join(
        DATASET_DIR,
        "prediction_summary.csv"
    )

    if not os.path.exists(path):
        return {
            "total_tests": 0,
            "category_agreement": 0,
            "priority_agreement": 0,
            "records": []
        }

    df = pd.read_csv(path)

    return {
        "total_tests": len(df),
        "category_agreement": int(
            df["Category Agreement"].sum()
        ),
        "priority_agreement": int(
            df["Priority Agreement"].sum()
        ),
        "records": df.to_dict(orient="records")
    }


def print_section(title, data):

    print(f"\n========== {title} ==========")

    if not data:
        print("No report available.")
        return

    print(pd.DataFrame(data).to_string(index=False))


if __name__ == "__main__":

    print("\n========== HOSTELCARE AI ANALYTICS ==========")

    try:
        analytics = get_complaint_analytics()

        print("\nTotal Database Complaints:")
        print(analytics["total_complaints"])

        print_section(
            "CATEGORY-WISE COMPLAINTS",
            analytics["categories"]
        )

        print_section(
            "PRIORITY-WISE COMPLAINTS",
            analytics["priorities"]
        )

        print_section(
            "STATUS-WISE COMPLAINTS",
            analytics["statuses"]
        )

        comparisons = get_model_comparison()

        for name, data in comparisons.items():
            print_section(
                name.replace("_", " ").upper(),
                data
            )

        cv_results = get_cross_validation_results()

        for name, data in cv_results.items():
            print_section(
                name.replace("_", " ").upper() + " CROSS VALIDATION",
                data
            )

        predictions = get_prediction_summary()

        print("\n========== PREDICTION TEST SUMMARY ==========")
        print("Total Test Cases:", predictions["total_tests"])
        print(
            "Category Agreement:",
            predictions["category_agreement"],
            "/",
            predictions["total_tests"]
        )
        print(
            "Priority Agreement:",
            predictions["priority_agreement"],
            "/",
            predictions["total_tests"]
        )

        print_section(
            "PREDICTION DETAILS",
            predictions["records"]
        )

    except Exception as error:
        print("\nAnalytics Error:", error)
