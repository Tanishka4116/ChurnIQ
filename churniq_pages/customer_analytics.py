import pandas as pd
import streamlit as st

from churniq_pages.common import format_currency, kpi_cards, page_heading, section_heading, TEAL, CORAL, GREEN


FILTER_KEYS = ("analytics_gender", "analytics_contract", "analytics_internet", "analytics_churn", "analytics_search", "analytics_page")


def _clear_filters():
    for key in FILTER_KEYS:
        st.session_state.pop(key, None)


def render(dataset):
    page_heading(
        "Customer Analytics",
        "Search, filter, sort, and explore every customer record in the source dataset.",
        "CUSTOMER INTELLIGENCE",
    )
    total = len(dataset)
    churned = int(dataset["Churn"].eq("Yes").sum())
    retained = total - churned
    kpi_cards(
        [
            ("Customers", f"{total:,}", "Records in the source CSV", TEAL),
            ("Churned", f"{churned:,}", "Churn = Yes", CORAL),
            ("Retained", f"{retained:,}", "Churn = No", GREEN),
        ]
    )

    section_heading("Explore customer records")
    if st.button("Clear filters", key="analytics_clear"):
        _clear_filters()
        st.rerun()

    search_col, gender_col, contract_col = st.columns([1.5, 1, 1])
    with search_col:
        search = st.text_input("Search customer ID", key="analytics_search", placeholder="e.g. 7590-VHVEG")
    with gender_col:
        gender = st.selectbox("Gender", ["All", "Female", "Male"], key="analytics_gender")
    with contract_col:
        contract = st.selectbox(
            "Contract",
            ["All"] + sorted(dataset["Contract"].dropna().unique().tolist()),
            key="analytics_contract",
        )

    internet_col, churn_col, size_col, sort_col = st.columns([1, 1, 1, 1.4])
    with internet_col:
        internet = st.selectbox(
            "Internet service",
            ["All"] + sorted(dataset["InternetService"].dropna().unique().tolist()),
            key="analytics_internet",
        )
    with churn_col:
        churn = st.selectbox("Churn status", ["All", "Yes", "No"], key="analytics_churn")
    with size_col:
        page_size = st.selectbox("Rows per page", [25, 50, 100], index=1)
    with sort_col:
        sort_by = st.selectbox(
            "Sort by",
            ["Customer ID", "Tenure", "Monthly Charges", "Total Charges", "Contract", "Churn"],
        )
    ascending = st.checkbox("Sort ascending", value=True)

    customers = dataset.copy()
    customers["Senior Citizen"] = customers["SeniorCitizen"].map({1: "Yes", 0: "No"})
    customers["Monthly Charges"] = pd.to_numeric(customers["MonthlyCharges"], errors="coerce")
    customers["Total Charges"] = pd.to_numeric(customers["TotalCharges"], errors="coerce")
    if search:
        customers = customers[
            customers["customerID"].astype(str).str.contains(
                search.strip(), case=False, na=False, regex=False
            )
        ]
    if gender != "All":
        customers = customers[customers["gender"] == gender]
    if contract != "All":
        customers = customers[customers["Contract"] == contract]
    if internet != "All":
        customers = customers[customers["InternetService"] == internet]
    if churn != "All":
        customers = customers[customers["Churn"] == churn]

    sort_mapping = {
        "Customer ID": "customerID",
        "Tenure": "tenure",
        "Monthly Charges": "Monthly Charges",
        "Total Charges": "Total Charges",
        "Contract": "Contract",
        "Churn": "Churn",
    }
    customers = customers.sort_values(sort_mapping[sort_by], ascending=ascending, na_position="last")
    filtered_total = len(customers)
    total_pages = max(1, (filtered_total + page_size - 1) // page_size)
    current_page = int(st.session_state.get("analytics_page", 1))
    current_page = min(current_page, total_pages)
    st.session_state["analytics_page"] = current_page
    current_page = st.number_input(
        "Page",
        min_value=1,
        max_value=total_pages,
        step=1,
        key="analytics_page",
        help=f"Showing page {current_page} of {total_pages}.",
    )
    start = (int(current_page) - 1) * page_size
    page_data = customers.iloc[start : start + page_size]
    st.caption(f"Showing {len(page_data):,} of {filtered_total:,} matching customers · {total:,} source records")

    display = page_data[
        [
            "customerID",
            "gender",
            "Senior Citizen",
            "Partner",
            "Dependents",
            "tenure",
            "InternetService",
            "Contract",
            "Monthly Charges",
            "Total Charges",
            "Churn",
        ]
    ].rename(
        columns={
            "customerID": "Customer ID",
            "gender": "Gender",
            "Partner": "Partner",
            "Dependents": "Dependents",
            "tenure": "Tenure (months)",
            "InternetService": "Internet Service",
            "Contract": "Contract",
            "Churn": "Churn",
        }
    )
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        column_config={
            "Monthly Charges": st.column_config.NumberColumn(format="$%.2f"),
            "Total Charges": st.column_config.NumberColumn(format="$%.2f"),
            "Tenure (months)": st.column_config.NumberColumn(format="%d"),
        },
    )

    if filtered_total:
        ids = customers["customerID"].astype(str).tolist()
        selected_id = st.selectbox("Customer details", ids, key="analytics_detail_id")
        selected = customers.loc[customers["customerID"].astype(str) == selected_id].iloc[0]
        with st.expander(f"Customer profile · {selected_id}", expanded=False):
            cols = st.columns(4)
            cols[0].metric("Tenure", f"{int(selected['tenure'])} months")
            cols[1].metric("Monthly charges", format_currency(selected["Monthly Charges"]))
            cols[2].metric("Total charges", format_currency(selected["Total Charges"]) if pd.notna(selected["Total Charges"]) else "Not available")
            cols[3].metric("Churn status", str(selected["Churn"]))
            st.write(
                {
                    "Gender": selected["gender"],
                    "Senior citizen": selected["Senior Citizen"],
                    "Partner": selected["Partner"],
                    "Dependents": selected["Dependents"],
                    "Internet service": selected["InternetService"],
                    "Contract": selected["Contract"],
                    "Payment method": selected["PaymentMethod"],
                }
            )
    else:
        st.info("No customers match the current filters.")
