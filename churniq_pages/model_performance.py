import pandas as pd
import plotly.express as px
import streamlit as st

from churniq_pages.common import (
    PALETTE,
    format_currency,
    kpi_cards,
    page_heading,
    section_heading,
    style_chart,
    TEAL,
)


def render(models):
    page_heading(
        "Model Performance",
        "Saved evaluation metrics for the trained classification and regression estimators.",
        "MODEL INTELLIGENCE",
    )
    section_heading("Classification models", "Values are the saved evaluation results; displayed as percentages.")
    classification = models["classification_metrics"]
    classification_rows = []
    for model_name, metrics in classification.items():
        classification_rows.append(
            {
                "Model": model_name,
                "Accuracy": float(metrics["Accuracy"]) * 100,
                "Precision": float(metrics["Precision"]) * 100,
                "Recall": float(metrics["Recall"]) * 100,
                "F1 Score": float(metrics["F1 Score"]) * 100,
            }
        )
    classification_df = pd.DataFrame(classification_rows)
    metric_names = ["Accuracy", "Precision", "Recall", "F1 Score"]
    selected_metric = st.selectbox("Compare models by", metric_names, key="saved_metric_choice")
    selected_best = classification_df.loc[classification_df[selected_metric].idxmax()]
    kpi_cards(
        [
            ("Top model by selected metric", selected_best["Model"], selected_metric, TEAL),
            ("Best score", f"{selected_best[selected_metric]:.2f}%", "Saved evaluation result", "#4C78A8"),
            ("Classifiers", str(len(classification_df)), "Saved classification estimators", "#8A79B8"),
        ]
    )

    comparison = classification_df.melt(
        id_vars="Model", var_name="Metric", value_name="Score (%)"
    )
    fig = px.bar(
        comparison,
        x="Model",
        y="Score (%)",
        color="Metric",
        barmode="group",
        color_discrete_sequence=PALETTE,
        hover_data={"Score (%)": ":.2f"},
    )
    fig.update_yaxes(range=[0, 100], ticksuffix="%")
    st.plotly_chart(style_chart(fig, 380), width="stretch", config={"displayModeBar": False})
    st.dataframe(
        classification_df,
        hide_index=True,
        width="stretch",
        column_config={
            metric: st.column_config.NumberColumn(format="%.2f%%")
            for metric in metric_names
        },
    )

    section_heading("Regression model", "Linear Regression metrics from the saved evaluation results.")
    regression = models["regression_metrics"]
    reg_cols = st.columns(4)
    regression_metrics = [
        ("MAE", "MAE"),
        ("MSE", "MSE"),
        ("RMSE", "RMSE"),
        ("R² score", "R2"),
    ]
    for column, (label, key) in zip(reg_cols, regression_metrics):
        value = float(regression[key])
        if key == "R2":
            display = f"{value:.4f}"
        elif key == "MSE":
            display = f"{value:.4f}"
        else:
            display = format_currency(value, 4)
        column.metric(label, display)

    st.caption(
        "The highlighted classifier is selected only by the chosen saved metric. "
        "The cross-validation results are shown separately in the Cross Validation section."
    )
