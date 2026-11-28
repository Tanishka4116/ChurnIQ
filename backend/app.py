from pathlib import Path
import json

import joblib
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "churniq_models" / "models.joblib"
CUSTOMER_DATA_PATH = BASE_DIR / "churniq_models" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
CROSS_VALIDATION_PATH = BASE_DIR / "churniq_models" / "cross_validation_results.json"

app = Flask(__name__)
CORS(app)

# Loaded once when Flask starts, so requests use the saved estimators directly.
try:
    MODELS = joblib.load(MODEL_PATH)
except Exception as exc:
    raise RuntimeError(f"Unable to load saved models from {MODEL_PATH}: {exc}") from exc

CLASSIFICATION_COLUMNS = MODELS["classification_columns"]
REGRESSION_COLUMNS = MODELS["regression_columns"]
CLASSIFICATION_MODEL = MODELS["logistic_model"]
REGRESSION_MODEL = MODELS["regression_model"]

VALID_VALUES = {
    "gender": {"Male", "Female"},
    "partner": {"Yes", "No"},
    "dependents": {"Yes", "No"},
    "phone": {"Yes", "No"},
    "lines": {"No phone service", "No", "Yes"},
    "internet": {"DSL", "Fiber optic", "No"},
    "security": {"No internet service", "No", "Yes"},
    "backup": {"No internet service", "No", "Yes"},
    "protection": {"No internet service", "No", "Yes"},
    "support": {"No internet service", "No", "Yes"},
    "tv": {"No internet service", "No", "Yes"},
    "movies": {"No internet service", "No", "Yes"},
    "contract": {"Month-to-month", "One year", "Two year"},
    "paperless": {"Yes", "No"},
    "payment": {
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    },
}

REQUIRED_FIELDS = (
    "gender",
    "senior",
    "partner",
    "dependents",
    "tenure",
    "phone",
    "lines",
    "internet",
    "security",
    "backup",
    "protection",
    "support",
    "tv",
    "movies",
    "contract",
    "paperless",
    "payment",
)


def _parse_senior(value):
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        numeric = int(value)
        if numeric == value and numeric in (0, 1):
            return numeric
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in ("1", "yes", "true"):
            return 1
        if normalized in ("0", "no", "false"):
            return 0
    raise ValueError("senior must be 0/1 or Yes/No")


def validate_customer(payload):
    if not isinstance(payload, dict):
        raise ValueError("Request body must be a JSON object")

    missing = [field for field in REQUIRED_FIELDS if field not in payload]
    if missing:
        raise ValueError("Missing required fields: " + ", ".join(missing))

    invalid = {}
    for field, valid_values in VALID_VALUES.items():
        value = payload[field]
        if not isinstance(value, str) or value not in valid_values:
            invalid[field] = {
                "value": value,
                "allowed": sorted(valid_values),
            }

    try:
        senior = _parse_senior(payload["senior"])
    except ValueError as exc:
        invalid["senior"] = {"value": payload["senior"], "allowed": [0, 1, "Yes", "No"]}
    except (TypeError, OverflowError):
        invalid["senior"] = {"value": payload["senior"], "allowed": [0, 1, "Yes", "No"]}

    try:
        tenure = float(payload["tenure"])
    except (TypeError, ValueError):
        invalid["tenure"] = {"value": payload["tenure"], "allowed": "numeric months from 0 to 72"}
    else:
        if not (0 <= tenure <= 72) or not float(tenure).is_integer():
            invalid["tenure"] = {"value": payload["tenure"], "allowed": "integer months from 0 to 72"}
        else:
            tenure = int(tenure)

    if invalid:
        raise ValueError({"message": "Invalid or missing customer values", "invalid_fields": invalid})

    return {
        "gender": payload["gender"],
        "senior": senior,
        "partner": payload["partner"],
        "dependents": payload["dependents"],
        "tenure": tenure,
        "phone": payload["phone"],
        "lines": payload["lines"],
        "internet": payload["internet"],
        "security": payload["security"],
        "backup": payload["backup"],
        "protection": payload["protection"],
        "support": payload["support"],
        "tv": payload["tv"],
        "movies": payload["movies"],
        "contract": payload["contract"],
        "paperless": payload["paperless"],
        "payment": payload["payment"],
    }


def preprocess_customer(payload, feature_columns):
    """
    Convert the frontend's 17 raw fields into the exact saved model DataFrame.

    feature_columns is passed directly from classification_columns or
    regression_columns; DataFrame construction never reorders or renames it.
    """
    customer = validate_customer(payload)

    encoded = {
        "SeniorCitizen": customer["senior"],
        "tenure": customer["tenure"],
        "gender_Male": int(customer["gender"] == "Male"),
        "Partner_Yes": int(customer["partner"] == "Yes"),
        "Dependents_Yes": int(customer["dependents"] == "Yes"),
        "PhoneService_Yes": int(customer["phone"] == "Yes"),
        "MultipleLines_No phone service": int(customer["lines"] == "No phone service"),
        "MultipleLines_Yes": int(customer["lines"] == "Yes"),
        "InternetService_Fiber optic": int(customer["internet"] == "Fiber optic"),
        "InternetService_No": int(customer["internet"] == "No"),
        "OnlineSecurity_No internet service": int(customer["security"] == "No internet service"),
        "OnlineSecurity_Yes": int(customer["security"] == "Yes"),
        "OnlineBackup_No internet service": int(customer["backup"] == "No internet service"),
        "OnlineBackup_Yes": int(customer["backup"] == "Yes"),
        "DeviceProtection_No internet service": int(customer["protection"] == "No internet service"),
        "DeviceProtection_Yes": int(customer["protection"] == "Yes"),
        "TechSupport_No internet service": int(customer["support"] == "No internet service"),
        "TechSupport_Yes": int(customer["support"] == "Yes"),
        "StreamingTV_No internet service": int(customer["tv"] == "No internet service"),
        "StreamingTV_Yes": int(customer["tv"] == "Yes"),
        "StreamingMovies_No internet service": int(customer["movies"] == "No internet service"),
        "StreamingMovies_Yes": int(customer["movies"] == "Yes"),
        "Contract_One year": int(customer["contract"] == "One year"),
        "Contract_Two year": int(customer["contract"] == "Two year"),
        "PaperlessBilling_Yes": int(customer["paperless"] == "Yes"),
        "PaymentMethod_Credit card (automatic)": int(
            customer["payment"] == "Credit card (automatic)"
        ),
        "PaymentMethod_Electronic check": int(
            customer["payment"] == "Electronic check"
        ),
        "PaymentMethod_Mailed check": int(
            customer["payment"] == "Mailed check"
        ),
    }

    missing = [column for column in feature_columns if column not in encoded]
    unexpected = [column for column in encoded if column not in feature_columns]
    if missing or unexpected:
        raise RuntimeError(
            "Preprocessing/model feature mismatch "
            f"(missing={missing}, unexpected={unexpected})"
        )

    # This dict lookup and DataFrame column sequence use the saved order exactly.
    return pd.DataFrame([[encoded[column] for column in feature_columns]], columns=feature_columns)


def request_json():
    payload = request.get_json(silent=True)
    if payload is None:
        raise ValueError("Request body must contain valid JSON")
    return payload


def churn_explanation(payload, churn_probability):
    """
    Produce heuristic explanations from the submitted customer values.
    These are clearly separate from the Logistic Regression prediction.
    """
    customer = validate_customer(payload)
    factors = []

    if customer["contract"] == "Month-to-month":
        factors.append("Month-to-month contract")
    if customer["internet"] == "Fiber optic":
        factors.append("Fiber optic internet service")
    if customer["tenure"] < 12:
        factors.append("Short tenure (less than 12 months)")
    elif customer["tenure"] > 48:
        factors.append("Long tenure (more than 48 months)")
    if customer["security"] == "No":
        factors.append("No online security add-on")
    if customer["support"] == "No":
        factors.append("No tech support add-on")
    if customer["payment"] == "Electronic check":
        factors.append("Electronic check payment method")

    if not factors:
        factors.append("No strong input-based retention factors identified")

    actions = []
    if customer["contract"] == "Month-to-month":
        actions.append("Offer a longer-term contract incentive")
    if customer["internet"] == "Fiber optic" and customer["security"] == "No":
        actions.append("Offer an online-security trial")
    if customer["support"] == "No":
        actions.append("Offer a tech-support trial or service review")
    if customer["payment"] == "Electronic check":
        actions.append("Offer enrollment in automatic payment")
    if customer["tenure"] < 12:
        actions.append("Schedule early-tenure onboarding follow-up")
    if churn_probability >= 0.33 and not actions:
        actions.append("Review the customer account and recent service experience")
    if churn_probability < 0.33:
        actions.append("Maintain regular engagement and offer applicable loyalty rewards")

    return factors, actions


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ChurnIQ backend is running",
        "modelsLoaded": True,
    })


@app.post("/api/predict/churn")
@app.post("/predict/churn")
def predict_churn():
    try:
        features = preprocess_customer(request_json(), CLASSIFICATION_COLUMNS)
        predicted_class = str(CLASSIFICATION_MODEL.predict(features)[0])
        probabilities = CLASSIFICATION_MODEL.predict_proba(features)[0]

        probability_by_class = {
            str(class_name): float(probability)
            for class_name, probability in zip(CLASSIFICATION_MODEL.classes_, probabilities)
        }
        churn_probability = probability_by_class.get("Yes", 0.0)
        risk = "Low" if churn_probability < 0.33 else "Medium" if churn_probability < 0.60 else "High"
        factors, actions = churn_explanation(request_json(), churn_probability)
        frontend_label = "Churn" if predicted_class == "Yes" else "No Churn"

        return jsonify({
            "predictedClass": predicted_class,
            "predicted_class": predicted_class,
            "label": frontend_label,
            "probabilities": probability_by_class,
            "probability": churn_probability,
            "risk": risk,
            "factors": factors,
            "actions": actions,
        })
    except ValueError as exc:
        if isinstance(exc.args[0], dict):
            return jsonify(exc.args[0]), 400
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        app.logger.exception("Churn prediction failed")
        return jsonify({"error": "Unable to generate churn prediction", "details": str(exc)}), 500


@app.post("/api/predict/charges")
@app.post("/predict/charges")
def predict_charges():
    try:
        features = preprocess_customer(request_json(), REGRESSION_COLUMNS)
        predicted_charge = float(REGRESSION_MODEL.predict(features)[0])
        return jsonify({
            "predictedMonthlyCharges": predicted_charge,
            "predicted_monthly_charges": predicted_charge,
            "amount": predicted_charge,
            "currency": "USD",
            "breakdown": None,
        })
    except ValueError as exc:
        if isinstance(exc.args[0], dict):
            return jsonify(exc.args[0]), 400
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        app.logger.exception("Monthly charges prediction failed")
        return jsonify({"error": "Unable to generate monthly charges prediction", "details": str(exc)}), 500


@app.get("/api/model-performance")
@app.get("/models/performance")
def model_performance():
    return jsonify({
        "classification": MODELS["classification_metrics"],
        "regression": MODELS["regression_metrics"],
    })


@app.get("/api/cross-validation")
def cross_validation():
    if not CROSS_VALIDATION_PATH.exists():
        return jsonify({
            "error": "Cross-validation results file is missing",
            "details": str(CROSS_VALIDATION_PATH),
        }), 404
    try:
        with CROSS_VALIDATION_PATH.open("r", encoding="utf-8") as result_file:
            results = json.load(result_file)
        return jsonify(results)
    except json.JSONDecodeError as exc:
        return jsonify({
            "error": "Cross-validation results file contains invalid JSON",
            "details": str(exc),
        }), 500
    except Exception as exc:
        app.logger.exception("Unable to load cross-validation results")
        return jsonify({
            "error": "Unable to load cross-validation results",
            "details": str(exc),
        }), 500


@app.get("/api/dashboard/summary")
@app.get("/dashboard/summary")
def dashboard_summary():
    """
    Calculate Dashboard chart values directly from the 7,043-row source CSV.
    This endpoint is read-only and does not use generated demo records.
    """
    try:
        customers = pd.read_csv(CUSTOMER_DATA_PATH)

        churn_counts = customers["Churn"].value_counts()
        retained = int(churn_counts.get("No", 0))
        churned = int(churn_counts.get("Yes", 0))
        total = len(customers)

        contract_counts = customers["Contract"].value_counts()
        contract = {
            contract_name: int(contract_counts.get(contract_name, 0))
            for contract_name in ("Month-to-month", "One year", "Two year")
        }

        internet = {}
        internet_types = ("DSL", "Fiber optic", "No")
        for internet_type in internet_types:
            subset = customers[customers["InternetService"] == internet_type]
            internet_churn = subset["Churn"].value_counts()
            internet[internet_type] = {
                "total": int(len(subset)),
                "churn": int(internet_churn.get("Yes", 0)),
            }

        bins = [0, 20, 40, 60, 80, 100, 120]
        charges = pd.to_numeric(customers["MonthlyCharges"], errors="coerce")
        labels = [f"${bins[index]}-${bins[index + 1]}" for index in range(len(bins) - 1)]
        counts = [
            int(((charges >= bins[index]) & (charges < bins[index + 1])).sum())
            for index in range(len(bins) - 1)
        ]

        return jsonify({
            "total": total,
            "churned": churned,
            "retained": retained,
            "churnRate": round(churned / total * 100, 2) if total else 0.0,
            "contract": contract,
            "internet": internet,
            "monthlyCharges": {
                "labels": labels,
                "counts": counts,
            },
        })
    except Exception as exc:
        app.logger.exception("Dashboard summary calculation failed")
        return jsonify({"error": "Unable to calculate dashboard summary", "details": str(exc)}), 500


@app.get("/api/segments/clusters")
@app.get("/segments/clusters")
def segment_clusters():
    """
    Run K-Means on the real IBM Telco CSV and return cluster assignments.
    customerID and Churn are excluded from clustering features.
    """
    try:
        customers = pd.read_csv(CUSTOMER_DATA_PATH)
        customers["TotalCharges"] = pd.to_numeric(customers["TotalCharges"], errors="coerce")
        customers["TotalCharges"] = customers["TotalCharges"].fillna(
            customers["TotalCharges"].median()
        )

        numerical_features = ["SeniorCitizen", "tenure", "MonthlyCharges", "TotalCharges"]
        categorical_features = [
            "gender",
            "Partner",
            "Dependents",
            "PhoneService",
            "MultipleLines",
            "InternetService",
            "OnlineSecurity",
            "OnlineBackup",
            "DeviceProtection",
            "TechSupport",
            "StreamingTV",
            "StreamingMovies",
            "Contract",
            "PaperlessBilling",
            "PaymentMethod",
        ]

        preprocessor = ColumnTransformer(
            transformers=[
                ("numeric", StandardScaler(), numerical_features),
                (
                    "categorical",
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                    categorical_features,
                ),
            ]
        )
        transformed = preprocessor.fit_transform(customers)

        n_clusters = 4
        model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_ids = model.fit_predict(transformed)
        customers["_Cluster"] = cluster_ids

        clusters = []
        for cluster_id in range(n_clusters):
            subset = customers[customers["_Cluster"] == cluster_id]
            if subset.empty:
                continue

            churn_counts = subset["Churn"].value_counts()
            churn_count = int(churn_counts.get("Yes", 0))
            size = len(subset)

            def dominant(column):
                counts = subset[column].value_counts()
                return str(counts.index[0]) if not counts.empty else None

            clusters.append({
                "cluster": cluster_id,
                "label": f"Cluster {cluster_id + 1}",
                "size": size,
                "share": round(size / len(customers) * 100, 2),
                "churnCount": churn_count,
                "churnRate": round(churn_count / size * 100, 2),
                "averageTenure": round(float(subset["tenure"].mean()), 2),
                "averageMonthlyCharges": round(float(subset["MonthlyCharges"].mean()), 2),
                "averageTotalCharges": round(float(subset["TotalCharges"].mean()), 2),
                "dominantContract": dominant("Contract"),
                "dominantInternetService": dominant("InternetService"),
            })

        clusters.sort(key=lambda item: item["cluster"])
        return jsonify({
            "algorithm": "K-Means",
            "preprocessing": "StandardScaler for numeric features; OneHotEncoder for categorical features",
            "features": numerical_features + categorical_features,
            "numberOfFeatures": len(numerical_features + categorical_features),
            "nClusters": n_clusters,
            "totalCustomers": len(customers),
            "clusters": clusters,
        })
    except Exception as exc:
        app.logger.exception("Customer segmentation failed")
        return jsonify({"error": "Unable to perform customer segmentation", "details": str(exc)}), 500


@app.get("/api/analytics/customers")
@app.get("/analytics/customers")
def analytics_customers():
    """
    Return the original CSV in the field names used by the live frontend table.
    This is read-only data access and does not use or alter the saved models.
    """
    try:
        customers = pd.read_csv(CUSTOMER_DATA_PATH)
        total_charges = pd.to_numeric(customers["TotalCharges"], errors="coerce").fillna(0)
        response = [
            {
                "id": row["customerID"],
                "Gender": row["gender"],
                "Senior": "Yes" if int(row["SeniorCitizen"]) == 1 else "No",
                "Partner": row["Partner"],
                "Dependents": row["Dependents"],
                "Tenure": int(row["tenure"]),
                "Internet": row["InternetService"],
                "Contract": row["Contract"],
                "Monthly": float(row["MonthlyCharges"]),
                "Total": float(total),
                "Churn": row["Churn"],
            }
            for (_, row), total in zip(customers.iterrows(), total_charges)
        ]
        return jsonify(response)
    except Exception as exc:
        app.logger.exception("Customer analytics query failed")
        return jsonify({"error": "Unable to load customer analytics", "details": str(exc)}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
