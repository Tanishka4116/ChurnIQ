import json
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from churniq_core import calculate_segments
from churniq_pages.common import (
    CORAL,
    GREEN,
    PALETTE,
    TEAL,
    format_percent,
    kpi_cards,
    page_heading,
    section_heading,
    style_chart,
)


def _report_data(dataset, models, cv_results, segments):
    total = len(dataset)
    churned = int(dataset["Churn"].eq("Yes").sum())
    retained = total - churned
    contracts = dataset["Contract"].value_counts().to_dict()
    classification = models["classification_metrics"]
    regression = models["regression_metrics"]
    return {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "dataset": {
            "name": "WA_Fn-UseC_-Telco-Customer-Churn.csv",
            "customers": total,
            "churned": churned,
            "retained": retained,
            "churn_rate_percent": churned / total * 100 if total else 0,
            "contract_distribution": {key: int(value) for key, value in contracts.items()},
        },
        "model_performance": {
            "classification": classification,
            "regression": {
                key: float(value) for key, value in regression.items()
            },
        },
        "cross_validation_available": cv_results is not None,
        "segmentation": {
            "algorithm": "K-Means",
            "cluster_count": int(len(segments)),
            "clusters": [
                {
                    "cluster": row["label"],
                    "customers": int(row["size"]),
                    "churn_rate_percent": float(row["churn_rate"]),
                    "average_tenure_months": float(row["average_tenure"]),
                    "average_monthly_charges": float(row["average_monthly_charges"]),
                    "dominant_contract": row["dominant_contract"],
                    "dominant_internet_service": row["dominant_internet"],
                }
                for _, row in segments.iterrows()
            ],
        },
    }


def render(dataset, models, cv_results):
    page_heading(
        "Reports",
        "Generate and export customer, retention, model, and segmentation summaries from actual project data.",
        "REPORTING",
    )
    with st.spinner("Preparing dataset and segmentation summaries…"):
        _, segments = calculate_segments(dataset)
    report = _report_data(dataset, models, cv_results, segments)
    total = report["dataset"]["customers"]
    churned = report["dataset"]["churned"]
    retained = report["dataset"]["retained"]
    kpi_cards(
        [
            ("Total customers", f"{total:,}", "Source dataset", TEAL),
            ("Churned", f"{churned:,}", "Churn = Yes", CORAL),
            ("Retained", f"{retained:,}", "Churn = No", GREEN),
            ("Churn rate", format_percent(report["dataset"]["churn_rate_percent"], 2), "Dataset-derived", "#8A79B8"),
        ]
    )
    st.caption(f"Report generated {datetime.fromisoformat(report['generated_at']).strftime('%Y-%m-%d %H:%M %Z')}")

    section_heading("Customer retention report")
    chart_a, chart_b = st.columns(2)
    with chart_a:
        churn_counts = dataset["Churn"].value_counts().reindex(["No", "Yes"], fill_value=0)
        churn_chart = px.pie(
            names=["Retained", "Churned"],
            values=[int(churn_counts["No"]), int(churn_counts["Yes"])],
            hole=0.62,
            color_discrete_sequence=[TEAL, CORAL],
        )
        st.plotly_chart(
            style_chart(churn_chart, 310),
            width="stretch",
            config={"displayModeBar": False},
        )
    with chart_b:
        contract_chart = px.bar(
            x=list(report["dataset"]["contract_distribution"].keys()),
            y=list(report["dataset"]["contract_distribution"].values()),
            color_discrete_sequence=[TEAL],
            labels={"x": "Contract", "y": "Customers"},
        )
        st.plotly_chart(
            style_chart(contract_chart, 310, False),
            width="stretch",
            config={"displayModeBar": False},
        )
    retention = pd.DataFrame(
        [
            {"Measure": "Total customers", "Value": total},
            {"Measure": "Churned customers", "Value": churned},
            {"Measure": "Retained customers", "Value": retained},
            {"Measure": "Churn rate (%)", "Value": report["dataset"]["churn_rate_percent"]},
        ]
    )
    st.dataframe(retention, hide_index=True, width="stretch")

    left, right = st.columns(2)
    with left:
        section_heading("Contract distribution")
        contracts = pd.DataFrame(
            [
                {"Contract": name, "Customers": int(count)}
                for name, count in report["dataset"]["contract_distribution"].items()
            ]
        ).sort_values("Customers", ascending=False)
        st.dataframe(contracts, hide_index=True, width="stretch")
    with right:
        section_heading("Classification performance")
        classification = pd.DataFrame.from_dict(
            report["model_performance"]["classification"], orient="index"
        ).rename_axis("Model").reset_index()
        st.dataframe(classification, hide_index=True, width="stretch")

    section_heading("Regression performance")
    regression = pd.DataFrame(
        [
            {"Metric": metric, "Value": value}
            for metric, value in report["model_performance"]["regression"].items()
        ]
    )
    st.dataframe(regression, hide_index=True, width="stretch")

    section_heading("Customer segmentation summary")
    segmentation_df = pd.DataFrame(report["segmentation"]["clusters"]).rename(
        columns={
            "cluster": "Cluster",
            "customers": "Customers",
            "churn_rate_percent": "Churn rate (%)",
            "average_tenure_months": "Average tenure (months)",
            "average_monthly_charges": "Average monthly charges",
            "dominant_contract": "Dominant contract",
            "dominant_internet_service": "Dominant internet service",
        }
    )
    st.dataframe(segmentation_df, hide_index=True, width="stretch")
    st.caption(
        "Cross-validation results are available in the report package."
        if cv_results is not None
        else "Cross-validation results are not available; no scores are included."
    )

    section_heading("Exports")
    json_payload = dict(report)
    if cv_results is not None:
        json_payload["cross_validation"] = cv_results
    csv_tables = [
        retention.assign(Report="Customer retention"),
        contracts.assign(Report="Contract distribution"),
        segmentation_df.assign(Report="Customer segmentation"),
    ]
    export_csv = pd.concat(csv_tables, ignore_index=True, sort=False).to_csv(index=False).encode("utf-8")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.download_button(
            "Download all customers (CSV)",
            data=dataset.to_csv(index=False).encode("utf-8"),
            file_name="churniq_customers.csv",
            mime="text/csv",
            width="stretch",
        )
    with col_b:
        st.download_button(
            "Download analytics summary (CSV)",
            data=export_csv,
            file_name="churniq_analytics_summary.csv",
            mime="text/csv",
            width="stretch",
        )
    with col_c:
        st.download_button(
            "Download report package (JSON)",
            data=json.dumps(json_payload, indent=2, allow_nan=False).encode("utf-8"),
            file_name="churniq_report.json",
            mime="application/json",
            width="stretch",
        )
