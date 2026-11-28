import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from churniq_pages.common import (
    CORAL,
    GREEN,
    TEAL,
    format_percent,
    kpi_cards,
    page_heading,
    section_heading,
    style_chart,
)


def render(dataset):
    page_heading(
        "Executive Overview",
        "Customer retention and churn intelligence, calculated from the IBM Telco dataset.",
        "OVERVIEW",
    )

    total = len(dataset)
    churned = int(dataset["Churn"].eq("Yes").sum())
    retained = int(dataset["Churn"].eq("No").sum())
    churn_rate = churned / total * 100 if total else 0
    kpi_cards(
        [
            ("Total customers", f"{total:,}", "Source dataset records", TEAL),
            ("Churned customers", f"{churned:,}", "Customers marked Churn = Yes", CORAL),
            ("Retained customers", f"{retained:,}", "Customers marked Churn = No", GREEN),
            ("Churn rate", format_percent(churn_rate, 2), "Churned / total customers", "#8A79B8"),
        ]
    )

    section_heading("Customer overview", "All visualizations below are calculated from the source CSV.")
    left, right = st.columns(2)
    with left:
        counts = dataset["Churn"].value_counts().reindex(["No", "Yes"], fill_value=0)
        fig = go.Figure(
            go.Pie(
                labels=["Retained", "Churned"],
                values=[int(counts["No"]), int(counts["Yes"])],
                hole=0.68,
                marker=dict(colors=[TEAL, CORAL], line=dict(color="#FFFFFF", width=4)),
                textinfo="percent",
                hovertemplate="%{label}: %{value:,} customers<extra></extra>",
            )
        )
        fig.update_layout(
            annotations=[
                dict(
                    text=f"<b>{total:,}</b><br><span style='font-size:11px'>customers</span>",
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(color="#172033", size=18),
                )
            ]
        )
        with st.container(border=True):
            section_heading("Churn distribution")
            st.plotly_chart(style_chart(fig, 320), width="stretch", config={"displayModeBar": False})
    with right:
        contract_order = ["Month-to-month", "One year", "Two year"]
        contract_counts = dataset["Contract"].value_counts().reindex(contract_order, fill_value=0)
        fig = px.bar(
            x=contract_counts.index,
            y=contract_counts.values,
            text=contract_counts.values,
            color_discrete_sequence=[TEAL],
        )
        fig.update_traces(
            texttemplate="%{text:,}",
            textposition="outside",
            marker_line_width=0,
            hovertemplate="%{x}: %{y:,} customers<extra></extra>",
        )
        fig.update_yaxes(title="Customers")
        with st.container(border=True):
            section_heading("Contract type distribution")
            st.plotly_chart(style_chart(fig, 320, False), width="stretch", config={"displayModeBar": False})

    left, right = st.columns(2)
    with left:
        internet = (
            dataset.groupby(["InternetService", "Churn"])
            .size()
            .rename("Customers")
            .reset_index()
        )
        internet["Status"] = internet["Churn"].map({"No": "Retained", "Yes": "Churned"})
        fig = px.bar(
            internet,
            x="InternetService",
            y="Customers",
            color="Status",
            barmode="stack",
            category_orders={"InternetService": ["DSL", "Fiber optic", "No"]},
            color_discrete_map={"Retained": TEAL, "Churned": CORAL},
            hover_data={"Churn": False},
        )
        fig.update_yaxes(title="Customers")
        with st.container(border=True):
            section_heading("Churn by internet service")
            st.plotly_chart(style_chart(fig, 330), width="stretch", config={"displayModeBar": False})
    with right:
        charges = dataset["MonthlyCharges"].astype(float)
        fig = px.histogram(
            x=charges,
            nbins=24,
            color_discrete_sequence=[TEAL],
            labels={"x": "Monthly charges (USD)", "y": "Customers"},
        )
        fig.update_traces(
            marker_line_color="#FFFFFF",
            marker_line_width=1,
            hovertemplate="$%{x:.2f}: %{y:,} customers<extra></extra>",
        )
        with st.container(border=True):
            section_heading("Monthly charges distribution")
            st.plotly_chart(style_chart(fig, 330, False), width="stretch", config={"displayModeBar": False})

    left, right = st.columns(2)
    with left:
        tenure = dataset.assign(TenureBand=pd.cut(
            dataset["tenure"],
            bins=[-1, 12, 24, 36, 48, 60, 72],
            labels=["0–12", "13–24", "25–36", "37–48", "49–60", "61–72 months"],
        ))
        tenure_summary = (
            tenure.groupby(["TenureBand", "Churn"], observed=False)
            .size()
            .rename("Customers")
            .reset_index()
        )
        tenure_summary["Status"] = tenure_summary["Churn"].map({"No": "Retained", "Yes": "Churned"})
        fig = px.bar(
            tenure_summary,
            x="TenureBand",
            y="Customers",
            color="Status",
            barmode="stack",
            color_discrete_map={"Retained": TEAL, "Churned": CORAL},
        )
        fig.update_yaxes(title="Customers")
        with st.container(border=True):
            section_heading("Customer tenure distribution")
            st.plotly_chart(style_chart(fig, 330), width="stretch", config={"displayModeBar": False})
    with right:
        contract_churn = (
            dataset.assign(Churned=dataset["Churn"].eq("Yes"))
            .groupby("Contract", observed=False)["Churned"]
            .mean()
            .reindex(contract_order)
            .mul(100)
            .rename("Churn rate")
            .reset_index()
        )
        fig = px.bar(
            contract_churn,
            x="Contract",
            y="Churn rate",
            text=contract_churn["Churn rate"].map(lambda value: f"{value:.1f}%"),
            color_discrete_sequence=[CORAL],
        )
        fig.update_traces(textposition="outside", hovertemplate="%{x}: %{y:.2f}%<extra></extra>")
        fig.update_yaxes(title="Churn rate", ticksuffix="%", rangemode="tozero")
        with st.container(border=True):
            section_heading("Churn rate by contract")
            st.plotly_chart(style_chart(fig, 330, False), width="stretch", config={"displayModeBar": False})

    section_heading("Dataset observations")
    contract_churn_values = (
        dataset.assign(_churn=dataset["Churn"].eq("Yes"))
        .groupby("Contract")["_churn"]
        .mean()
        .mul(100)
        .sort_values(ascending=False)
    )
    highest_contract = contract_churn_values.index[0]
    internet_churn = (
        dataset.assign(_churn=dataset["Churn"].eq("Yes"))
        .groupby("InternetService")["_churn"]
        .mean()
        .mul(100)
        .sort_values(ascending=False)
    )
    st.markdown(
        f"""
        <div class="insight-strip">
          <div><strong>{format_percent(contract_churn_values.iloc[0], 1)}</strong>
          <span>churn rate for {highest_contract} customers, the highest contract-level rate in this dataset.</span></div>
          <div><strong>{internet_churn.index[0]}</strong>
          <span>has the highest observed churn rate among internet service groups.</span></div>
          <div><strong>{dataset['tenure'].median():.0f} months</strong>
          <span>is the dataset median customer tenure.</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
