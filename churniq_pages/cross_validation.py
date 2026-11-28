import pandas as pd
import plotly.express as px
import streamlit as st

from churniq_pages.common import PALETTE, page_heading, section_heading, style_chart


CLASSIFICATION_METRICS = ("accuracy", "precision", "recall", "f1")
REGRESSION_METRICS = ("mae", "mse", "rmse", "r2")
METRIC_LABELS = {
    "accuracy": "Accuracy",
    "precision": "Precision",
    "recall": "Recall",
    "f1": "F1 score",
    "mae": "MAE",
    "mse": "MSE",
    "rmse": "RMSE",
    "r2": "R²",
}


def _summary_table(models, metric_names):
    rows = []
    for model_name, result in models.items():
        if result["model_type"] not in ("classification", "regression"):
            continue
        metrics = result["metrics"]
        row = {
            "Model": model_name,
            "Folds": int(result["n_folds"]),
            "Validation": "StratifiedKFold" if result["model_type"] == "classification" else "KFold",
        }
        for metric in metric_names:
            if metric in metrics:
                scale = 100 if result["model_type"] == "classification" else 1
                row[f"{METRIC_LABELS[metric]} mean"] = metrics[metric]["mean"] * scale
                row[f"{METRIC_LABELS[metric]} std"] = metrics[metric]["std"] * scale
        rows.append(row)
    return pd.DataFrame(rows)


def render(results):
    page_heading(
        "5-Fold Cross-Validation",
        "Fold-level results and score variability from the saved cross-validation run.",
        "MODEL INTELLIGENCE",
    )
    if not results:
        st.error("Cross-validation results are not available. The saved results file is missing.")
        return

    metadata = results["cross_validation"]
    dataset_metadata = results["dataset"]
    st.markdown(
        f"""
        <div class="status-banner">
          <strong>{metadata['n_folds']}-fold evaluation</strong>
          <span>{metadata['classification_splitter']} for classification · {metadata['regression_splitter']} for regression · random state {metadata['random_state']}</span>
          <span>{dataset_metadata['classification_training_size']:,} training records; the holdout set was kept separate.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.info(
        "5-Fold Cross-Validation divides the training data into five parts. Each part is used once for validation while the remaining four parts are used for training. The final result is calculated by averaging the five evaluation scores."
    )

    model_results = results["models"]
    classification = {
        name: value for name, value in model_results.items()
        if value["model_type"] == "classification"
    }
    regression = {
        name: value for name, value in model_results.items()
        if value["model_type"] == "regression"
    }

    section_heading("Classification results", "Positive class is Churn = Yes. Means and standard deviations are calculated across folds.")
    class_table = _summary_table(classification, CLASSIFICATION_METRICS)
    st.dataframe(
        class_table,
        hide_index=True,
        width="stretch",
        column_config={
            name: st.column_config.NumberColumn(format="%.2f%%")
            for name in class_table.columns
            if name.endswith("mean") or name.endswith("std")
        },
    )
    chart_rows = []
    for model_name, result in classification.items():
        for metric in ("accuracy", "f1"):
            chart_rows.append(
                {
                    "Model": model_name,
                    "Metric": METRIC_LABELS[metric],
                    "Mean (%)": result["metrics"][metric]["mean"] * 100,
                    "Std (%)": result["metrics"][metric]["std"] * 100,
                }
            )
    class_chart = px.bar(
        pd.DataFrame(chart_rows),
        x="Model",
        y="Mean (%)",
        color="Metric",
        barmode="group",
        error_y="Std (%)",
        color_discrete_sequence=PALETTE,
        hover_data={"Mean (%)": ":.2f", "Std (%)": ":.2f"},
    )
    class_chart.update_yaxes(ticksuffix="%", rangemode="tozero")
    st.plotly_chart(style_chart(class_chart, 360), width="stretch", config={"displayModeBar": False})

    section_heading("Regression results", "Linear Regression scores are from the same five fold-local evaluations.")
    regression_table = _summary_table(regression, REGRESSION_METRICS)
    st.dataframe(
        regression_table,
        hide_index=True,
        width="stretch",
        column_config={
            name: st.column_config.NumberColumn(format="%.6f")
            for name in regression_table.columns
            if name.endswith("mean") or name.endswith("std")
        },
    )

    section_heading("Individual fold scores")
    for model_name, result in model_results.items():
        with st.expander(model_name):
            fold_rows = []
            for index, fold in enumerate(result["fold_scores"], start=1):
                row = {"Fold": index}
                row.update(
                    {
                        METRIC_LABELS[metric]: float(value)
                        for metric, value in fold.items()
                    }
                )
                fold_rows.append(row)
            st.dataframe(pd.DataFrame(fold_rows), hide_index=True, width="stretch")
            variability = [
                (
                    METRIC_LABELS[metric],
                    stats["std"] / max(abs(stats["mean"]), 1e-12) * 100,
                )
                for metric, stats in result["metrics"].items()
            ]
            lowest = min(variability, key=lambda item: item[1])
            highest = max(variability, key=lambda item: item[1])
            st.caption(
                f"Relative fold variability (standard deviation / absolute mean): "
                f"lowest is {lowest[0]} ({lowest[1]:.3f}%); highest is {highest[0]} ({highest[1]:.3f}%)."
            )
