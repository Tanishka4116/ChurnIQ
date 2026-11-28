import streamlit as st

from churniq_pages.common import (
    CORAL,
    GREEN,
    TEAL,
    format_currency,
    page_heading,
    section_heading,
)


FIELD_KEYS = (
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


OPTIONS = {
    "gender": ["Female", "Male"],
    "partner": ["No", "Yes"],
    "dependents": ["No", "Yes"],
    "phone": ["Yes", "No"],
    "lines": ["No phone service", "No", "Yes"],
    "internet": ["DSL", "Fiber optic", "No"],
    "security": ["No internet service", "No", "Yes"],
    "backup": ["No internet service", "No", "Yes"],
    "protection": ["No internet service", "No", "Yes"],
    "support": ["No internet service", "No", "Yes"],
    "tv": ["No internet service", "No", "Yes"],
    "movies": ["No internet service", "No", "Yes"],
    "contract": ["Month-to-month", "One year", "Two year"],
    "paperless": ["Yes", "No"],
    "payment": [
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    ],
}


LABELS = {
    "gender": "Gender",
    "senior": "Senior citizen",
    "partner": "Partner",
    "dependents": "Dependents",
    "tenure": "Tenure (months)",
    "phone": "Phone service",
    "lines": "Multiple lines",
    "internet": "Internet service",
    "security": "Online security",
    "backup": "Online backup",
    "protection": "Device protection",
    "support": "Tech support",
    "tv": "Streaming TV",
    "movies": "Streaming movies",
    "contract": "Contract",
    "paperless": "Paperless billing",
    "payment": "Payment method",
}


def _select_dependent_value(label, options, default, key):
    if key in st.session_state and st.session_state[key] not in options:
        st.session_state.pop(key)
    return st.selectbox(label, options, index=options.index(default), key=key)


def _render_customer_form(form_key, submit_label):
    section_heading("Customer profile")
    basic_a, basic_b, basic_c = st.columns(3)
    with basic_a:
        gender = st.selectbox(LABELS["gender"], OPTIONS["gender"], key=f"{form_key}_gender")
        senior = st.selectbox(
            LABELS["senior"],
            [0, 1],
            format_func=lambda value: "Yes" if value else "No",
            key=f"{form_key}_senior",
        )
    with basic_b:
        partner = st.selectbox(LABELS["partner"], OPTIONS["partner"], key=f"{form_key}_partner")
        dependents = st.selectbox(LABELS["dependents"], OPTIONS["dependents"], key=f"{form_key}_dependents")
    with basic_c:
        tenure = st.number_input(
            LABELS["tenure"],
            min_value=0,
            max_value=72,
            value=12,
            step=1,
            key=f"{form_key}_tenure",
        )

    section_heading("Services")
    service_a, service_b, service_c = st.columns(3)
    with service_a:
        phone = st.selectbox(LABELS["phone"], OPTIONS["phone"], key=f"{form_key}_phone")
        line_options = ["No phone service"] if phone == "No" else ["No", "Yes"]
        lines = _select_dependent_value(
            LABELS["lines"],
            line_options,
            "No phone service" if phone == "No" else "No",
            f"{form_key}_lines",
        )
        internet = st.selectbox(LABELS["internet"], OPTIONS["internet"], key=f"{form_key}_internet")
        addon_options = (
            ["No internet service"] if internet == "No" else ["No", "Yes"]
        )
        addon_default = "No internet service" if internet == "No" else "No"
        security = _select_dependent_value(
            LABELS["security"], addon_options, addon_default, f"{form_key}_security"
        )
    with service_b:
        backup = _select_dependent_value(
            LABELS["backup"], addon_options, addon_default, f"{form_key}_backup"
        )
        protection = _select_dependent_value(
            LABELS["protection"], addon_options, addon_default, f"{form_key}_protection"
        )
        support = _select_dependent_value(
            LABELS["support"], addon_options, addon_default, f"{form_key}_support"
        )
    with service_c:
        tv = _select_dependent_value(
            LABELS["tv"], addon_options, addon_default, f"{form_key}_tv"
        )
        movies = _select_dependent_value(
            LABELS["movies"], addon_options, addon_default, f"{form_key}_movies"
        )

    section_heading("Billing & contract")
    billing_a, billing_b, billing_c = st.columns(3)
    with billing_a:
        contract = st.selectbox(LABELS["contract"], OPTIONS["contract"], key=f"{form_key}_contract")
    with billing_b:
        paperless = st.selectbox(LABELS["paperless"], OPTIONS["paperless"], key=f"{form_key}_paperless")
    with billing_c:
        payment = st.selectbox(LABELS["payment"], OPTIONS["payment"], key=f"{form_key}_payment")

    submitted = st.button(
        submit_label, key=f"{form_key}_submit", type="primary", width="stretch"
    )

    customer = {
        "gender": gender,
        "senior": senior,
        "partner": partner,
        "dependents": dependents,
        "tenure": tenure,
        "phone": phone,
        "lines": lines,
        "internet": internet,
        "security": security,
        "backup": backup,
        "protection": protection,
        "support": support,
        "tv": tv,
        "movies": movies,
        "contract": contract,
        "paperless": paperless,
        "payment": payment,
    }
    return customer, submitted


def _reset_form(form_key, result_key):
    if st.button("Reset inputs", key=f"{form_key}_reset"):
        for field in FIELD_KEYS:
            st.session_state.pop(f"{form_key}_{field}", None)
        st.session_state.pop(result_key, None)
        st.rerun()


def render_churn(backend):
    page_heading(
        "Churn Prediction",
        "Estimate a customer's likelihood to churn with the saved Logistic Regression model.",
        "CUSTOMER INTELLIGENCE",
    )
    section_heading("Customer inputs", "Complete the profile to score the customer's churn probability.")
    result_key = "churn_prediction_result"
    form_key = "churn_form"
    _reset_form(form_key, result_key)
    customer, submitted = _render_customer_form(form_key, "Predict churn")

    if submitted:
        try:
            backend["validate_customer"](customer)
            features = backend["preprocess_customer"](
                customer, backend["classification_columns"]
            )
            estimator = backend["classification_model"]
            prediction = str(estimator.predict(features)[0])
            probabilities = {
                str(label): float(value)
                for label, value in zip(
                    estimator.classes_, estimator.predict_proba(features)[0]
                )
            }
            churn_probability = probabilities.get("Yes")
            if churn_probability is None:
                raise RuntimeError("The saved classifier does not provide a 'Yes' class probability.")
            st.session_state[result_key] = {
                "prediction": prediction,
                "probabilities": probabilities,
                "risk": (
                    "Low"
                    if churn_probability < 0.33
                    else "Medium"
                    if churn_probability < 0.60
                    else "High"
                ),
            }
        except ValueError as exc:
            detail = exc.args[0]
            st.error(detail.get("message", str(detail)) if isinstance(detail, dict) else str(exc))
        except Exception as exc:
            st.error(f"Could not generate the churn prediction: {exc}")

    result = st.session_state.get(result_key)
    if result:
        section_heading("Prediction result")
        churn_probability = result["probabilities"]["Yes"]
        is_churn = result["prediction"] == "Yes"
        color = CORAL if is_churn else GREEN
        st.markdown(
            f"""
            <div class="result-card" style="--result-color:{color}">
              <div class="result-overline">SAVED LOGISTIC REGRESSION MODEL</div>
              <div class="result-main">{'Churn predicted' if is_churn else 'Retention predicted'}</div>
              <div class="result-copy">Predicted class: {result['prediction']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        columns = st.columns(3)
        columns[0].metric("Churn probability", f"{churn_probability * 100:.2f}%")
        columns[1].metric("No-churn probability", f"{result['probabilities'].get('No', 0) * 100:.2f}%")
        columns[2].metric("Risk band", result["risk"])
        st.caption("Risk bands are derived from the model's churn probability: Low < 33%, Medium < 60%, otherwise High.")


def render_charges(backend):
    page_heading(
        "Monthly Charges Prediction",
        "Estimate monthly charges with the saved Linear Regression model.",
        "CUSTOMER INTELLIGENCE",
    )
    section_heading("Customer inputs", "The model receives the same validated 17-field profile used for churn scoring.")
    result_key = "charges_prediction_result"
    form_key = "charges_form"
    _reset_form(form_key, result_key)
    customer, submitted = _render_customer_form(form_key, "Predict monthly charges")

    if submitted:
        try:
            backend["validate_customer"](customer)
            features = backend["preprocess_customer"](
                customer, backend["regression_columns"]
            )
            predicted_charges = float(
                backend["regression_model"].predict(features)[0]
            )
            st.session_state[result_key] = predicted_charges
        except ValueError as exc:
            detail = exc.args[0]
            st.error(detail.get("message", str(detail)) if isinstance(detail, dict) else str(exc))
        except Exception as exc:
            st.error(f"Could not generate the monthly charges prediction: {exc}")

    if result_key in st.session_state:
        section_heading("Prediction result")
        st.markdown(
            f"""
            <div class="result-card" style="--result-color:{TEAL}">
              <div class="result-overline">SAVED LINEAR REGRESSION MODEL</div>
              <div class="result-main">{format_currency(st.session_state[result_key])}</div>
              <div class="result-copy">Estimated monthly charges (USD)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption("This estimate is the direct output of the saved Linear Regression estimator; no component breakdown is inferred.")
