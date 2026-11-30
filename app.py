from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

from feature_extraction import extract_features
from vulnerability_detection import (
    analyze_password,
    load_common_passwords,
    predict_strength,
)


# -------------------------------------------------------------------
# 1. PROJECT PATHS AND FLASK CONFIGURATION
# -------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "trained_models"

DATASET_FILE = (
    BASE_DIR
    / "Dataset"
    / "Processed"
    / "Password Strength Classifier_features.csv"
)

RANDOM_FOREST_FILE = MODEL_DIR / "random_forest.joblib"
DECISION_TREE_FILE = MODEL_DIR / "decision_tree.joblib"

app = Flask(__name__, template_folder="templates", static_folder="static")


# -------------------------------------------------------------------
# 2. LOAD SAVED MODELS AND COMMON PASSWORD DATA
# -------------------------------------------------------------------

def load_saved_model(model_path):
    """Load a saved model bundle; return None if it is unavailable."""

    if not model_path.is_file():
        print(f"Model file not found: {model_path}")
        return None

    try:
        saved_data = joblib.load(model_path)

        # The training scripts save a dictionary containing the model,
        # feature names, and evaluation metrics.
        if isinstance(saved_data, dict) and "model" in saved_data:
            return saved_data

        # Also support a file containing only a fitted model.
        return {
            "model": saved_data,
            "feature_names": None,
            "metrics": {},
        }

    except Exception as error:
        print(f"Could not load {model_path.name}: {error}")
        return None


random_forest_data = load_saved_model(RANDOM_FOREST_FILE)
decision_tree_data = load_saved_model(DECISION_TREE_FILE)

try:
    common_passwords = load_common_passwords()
except (FileNotFoundError, KeyError, OSError) as error:
    print(f"Common-password list could not be loaded: {error}")
    common_passwords = set()


# -------------------------------------------------------------------
# 3. WEBSITE HOME PAGE
# -------------------------------------------------------------------

@app.route("/")
def home():
    """Display the main PasswordGuard AI website."""
    return render_template("index.html")


# -------------------------------------------------------------------
# 4. PASSWORD ANALYSIS API
# -------------------------------------------------------------------

def get_model_result(password, saved_model, model_name):
    """Analyze a password using one saved machine-learning model."""

    if saved_model is None:
        return None

    # Extract the password features.
    features = extract_features(password)

    # Make sure the feature order matches the model's training data.
    expected_features = saved_model.get("feature_names")

    if expected_features and list(features.keys()) != list(expected_features):
        raise ValueError(
            f"{model_name} feature names do not match the current "
            "feature extraction function. Retrain the model."
        )

    model = saved_model["model"]

    # Get the model's direct prediction.
    prediction = predict_strength(
        features,
        model=model,
        model_name=model_name,
    )

    # Run the existing vulnerability detection and recommendation logic.
    assessment = analyze_password(
        password,
        model=model,
        common_passwords=common_passwords,
        model_name=model_name,
    )

    return {
        "prediction": prediction,
        "assessment": assessment,
    }


@app.route("/api/analyze", methods=["POST"])
@app.route("/analyze", methods=["POST"])
def analyze():
    """Receive a password and return analysis from both models."""

    data = request.get_json(silent=True)

    if data is None:
        data = request.form

    password = data.get("password", "") if data else ""

    # Validate the submitted password.
    if not isinstance(password, str) or not password:
        return jsonify({
            "success": False,
            "error": "Please enter a sample password to analyze.",
        }), 400

    if len(password) > 256:
        return jsonify({
            "success": False,
            "error": "Please use no more than 256 characters.",
        }), 400

    if any(ord(character) < 32 or ord(character) == 127 for character in password):
        return jsonify({
            "success": False,
            "error": "Control characters are not supported. Spaces are allowed.",
        }), 400

    # Make sure at least one trained model is available.
    if random_forest_data is None and decision_tree_data is None:
        return jsonify({
            "success": False,
            "error": (
                "No trained models are available. Run train_random_forest.py "
                "and train_decision_tree.py first."
            ),
        }), 503

    try:
        # Run the password through both models.
        random_forest_result = get_model_result(
            password,
            random_forest_data,
            "random_forest",
        )

        decision_tree_result = get_model_result(
            password,
            decision_tree_data,
            "decision_tree",
        )

        # Use Random Forest for the main summary when available.
        primary_result = random_forest_result or decision_tree_result
        primary_assessment = primary_result["assessment"]

        return jsonify({
            "success": True,
            "strength": primary_assessment["strength"],
            "risk": primary_assessment["risk"],

            "random_forest": random_forest_result,
            "decision_tree": decision_tree_result,

            "features": primary_assessment["features"],
            "common_password_match": (
                primary_assessment["common_password_match"]
            ),
            "vulnerabilities": primary_assessment["vulnerabilities"],
            "recommendations": primary_assessment["recommendations"],
            "limitations": primary_assessment["limitations"],
        })

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error),
        }), 400

    except Exception:
        app.logger.exception("Password analysis failed")

        return jsonify({
            "success": False,
            "error": (
                "The password could not be analyzed. "
                "Check the server terminal."
            ),
        }), 500
    
# -------------------------------------------------------------------
# 5. DASHBOARD DATA
# -------------------------------------------------------------------

def get_model_metrics(saved_model):
    """Get saved evaluation metrics for a trained model."""

    if saved_model is None:
        return None

    metrics = saved_model.get("metrics", {})
    accuracy = metrics.get("accuracy")

    return {
        "accuracy": accuracy,
        "accuracy_percent": (
            round(accuracy * 100, 2)
            if accuracy is not None
            else None
        ),
        "train_rows": metrics.get("train_rows"),
        "test_rows": metrics.get("test_rows"),
        "split": metrics.get("split"),
    }


def get_dataset_statistics():
    """Read the processed feature dataset and summarize its contents."""

    if not DATASET_FILE.is_file():
        return {
            "available": False,
            "message": "Processed feature dataset was not found.",
            "rows": None,
            "columns": None,
            "feature_count": None,
            "strength_distribution": {},
        }

    try:
        data = pd.read_csv(DATASET_FILE)

        strength_distribution = {}

        if "strength" in data.columns:
            labels = {
                0: "Weak",
                1: "Medium",
                2: "Strong",
            }

            counts = data["strength"].value_counts().sort_index()

            for label, count in counts.items():
                try:
                    display_label = labels.get(int(label), str(label))
                except (TypeError, ValueError):
                    display_label = str(label)

                strength_distribution[display_label] = int(count)

        feature_count = len(data.columns)

        if "strength" in data.columns:
            feature_count -= 1

        return {
            "available": True,
            "rows": int(len(data)),
            "columns": int(len(data.columns)),
            "feature_count": int(feature_count),
            "strength_distribution": strength_distribution,
        }

    except Exception:
        app.logger.exception(
            "Could not read the processed feature dataset"
        )

        return {
            "available": False,
            "message": "The processed feature dataset could not be read.",
            "rows": None,
            "columns": None,
            "feature_count": None,
            "strength_distribution": {},
        }


@app.route("/api/dashboard", methods=["GET"])
def dashboard_data():
    """Return dataset statistics and model accuracy to the website."""

    return jsonify({
        "success": True,
        "dataset": get_dataset_statistics(),
        "random_forest": get_model_metrics(random_forest_data),
        "decision_tree": get_model_metrics(decision_tree_data),
    })


# -------------------------------------------------------------------
# 6. START THE LOCAL DEVELOPMENT SERVER
# -------------------------------------------------------------------

if __name__ == "__main__":

    print("\nStarting PasswordGuard AI...")

    print(
        "Random Forest loaded:",
        random_forest_data is not None,
    )

    print(
        "Decision Tree loaded:",
        decision_tree_data is not None,
    )

    print(
        "Common passwords loaded:",
        len(common_passwords),
    )

    print("\nOpen http://127.0.0.1:5000 in your browser.\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
    )