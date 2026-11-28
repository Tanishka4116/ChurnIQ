from churniq_core import (
    CROSS_VALIDATION_PATH,
    DATASET_PATH,
    MODEL_PATH,
    PROJECT_ROOT,
)
from churniq_pages.common import page_heading, section_heading
import streamlit as st


APP_VERSION = "1.0.0"


def render(dataset, models, cv_results):
    page_heading(
        "Settings",
        "Application and data availability information for this ChurnIQ installation.",
        "SYSTEM",
    )
    section_heading("Application information")
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Application", "ChurnIQ")
    col_b.metric("Version", APP_VERSION)
    col_c.metric("Runtime", "Streamlit")

    section_heading("Data & model status")
    dataset_status = DATASET_PATH.is_file()
    model_status = MODEL_PATH.is_file()
    cv_status = cv_results is not None
    statuses = [
        {"Resource": "IBM Telco customer dataset", "Status": "Available" if dataset_status else "Missing", "Details": f"{len(dataset):,} records · {DATASET_PATH.name}"},
        {"Resource": "Saved model bundle", "Status": "Available" if model_status else "Missing", "Details": MODEL_PATH.name},
        {"Resource": "Cross-validation results", "Status": "Available" if cv_status else "Missing", "Details": CROSS_VALIDATION_PATH.name},
    ]
    st.dataframe(statuses, hide_index=True, width="stretch")

    section_heading("Available saved estimators")
    estimator_keys = [
        ("Logistic Regression", "logistic_model"),
        ("Decision Tree", "decision_tree_model"),
        ("Random Forest", "random_forest_model"),
        ("Linear Regression", "regression_model"),
    ]
    estimator_rows = [
        {
            "Estimator": label,
            "Status": "Loaded" if models.get(key) is not None else "Unavailable",
            "Class": type(models[key]).__name__ if models.get(key) is not None else "—",
        }
        for label, key in estimator_keys
    ]
    st.dataframe(estimator_rows, hide_index=True, width="stretch")
    st.caption(
        f"Project root: {PROJECT_ROOT} · Dataset records loaded: {len(dataset):,}."
    )

    section_heading("Refresh local data")
    st.write("Reload the source CSV, saved models, and cross-validation JSON from their current local files.")
    if st.button("Reload data and models", type="primary"):
        st.cache_data.clear()
        st.cache_resource.clear()
        st.rerun()
