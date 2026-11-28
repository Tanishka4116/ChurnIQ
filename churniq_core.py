import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parent
DATASET_PATH = PROJECT_ROOT / "churniq_models" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
MODEL_PATH = PROJECT_ROOT / "churniq_models" / "models.joblib"
CROSS_VALIDATION_PATH = PROJECT_ROOT / "churniq_models" / "cross_validation_results.json"


@st.cache_data
def load_dataset():
    if not DATASET_PATH.is_file():
        raise FileNotFoundError(f"Customer dataset was not found: {DATASET_PATH}")
    return pd.read_csv(DATASET_PATH)


@st.cache_resource
def load_prediction_backend():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Saved models were not found: {MODEL_PATH}")

    # Reuse the Flask app's validation and feature-ordering functions without
    # starting its server; load the model bundle here so Settings can refresh it.
    from backend.app import (
        preprocess_customer,
        validate_customer,
    )

    models = joblib.load(MODEL_PATH)
    return {
        "models": models,
        "classification_columns": models["classification_columns"],
        "regression_columns": models["regression_columns"],
        "classification_model": models["logistic_model"],
        "regression_model": models["regression_model"],
        "preprocess_customer": preprocess_customer,
        "validate_customer": validate_customer,
    }


@st.cache_data
def load_cross_validation():
    if not CROSS_VALIDATION_PATH.is_file():
        return None
    with CROSS_VALIDATION_PATH.open("r", encoding="utf-8") as result_file:
        return json.load(result_file)


@st.cache_data
def calculate_segments(dataset):
    customers = dataset.copy()
    customers["TotalCharges"] = pd.to_numeric(
        customers["TotalCharges"], errors="coerce"
    )
    customers["TotalCharges"] = customers["TotalCharges"].fillna(
        customers["TotalCharges"].median()
    )

    numeric_features = ["SeniorCitizen", "tenure", "MonthlyCharges", "TotalCharges"]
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

    # Churn and customerID are deliberately excluded from the clustering input.
    clustering_features = customers[numeric_features + categorical_features]
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), numeric_features),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                categorical_features,
            ),
        ]
    )
    transformed = preprocessor.fit_transform(clustering_features)
    cluster_ids = KMeans(n_clusters=4, random_state=42, n_init=10).fit_predict(
        transformed
    )
    customers["Cluster"] = cluster_ids

    summaries = []
    for cluster_id in range(4):
        subset = customers[customers["Cluster"] == cluster_id]
        if subset.empty:
            continue
        churned = int(subset["Churn"].eq("Yes").sum())
        summaries.append(
            {
                "cluster": cluster_id,
                "label": f"Cluster {cluster_id + 1}",
                "size": len(subset),
                "share": len(subset) / len(customers) * 100,
                "churned": churned,
                "churn_rate": churned / len(subset) * 100,
                "average_tenure": subset["tenure"].mean(),
                "average_monthly_charges": subset["MonthlyCharges"].mean(),
                "average_total_charges": subset["TotalCharges"].mean(),
                "dominant_contract": subset["Contract"].mode().iat[0],
                "dominant_internet": subset["InternetService"].mode().iat[0],
            }
        )
    return customers, pd.DataFrame(summaries)
