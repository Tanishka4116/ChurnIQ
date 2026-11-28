# ChurnIQ – Customer Churn Analytics & Prediction System

**Turning Customer Data into Actionable Insights**

ChurnIQ is a machine learning-powered customer analytics and churn prediction platform designed to help businesses understand customer behaviour, identify customers at risk of leaving, and make data-driven retention decisions.

The platform combines data analysis, predictive modelling, customer segmentation, and interactive visualizations in a unified dashboard.

## Live Application

🚀 **Live Demo:** [Add your Streamlit deployment URL here]

📂 **GitHub Repository:** https://github.com/Tanishka4116/ChurnIQ

## Project Overview

Customer churn is a major challenge for businesses operating on subscription-based models. Losing customers directly affects revenue and long-term business growth.

ChurnIQ addresses this problem by analysing customer data and applying machine learning techniques to:

- Identify customers who are likely to churn.
- Predict customer churn based on customer attributes.
- Estimate monthly customer charges.
- Analyse customer behaviour and subscription patterns.
- Segment customers into meaningful groups.
- Evaluate machine learning model performance.

## Key Features

ChurnIQ provides nine integrated modules:

### 1. Executive Dashboard
- Overview of total customers, churned customers, and retained customers.
- Overall churn rate and important business KPIs.
- Interactive charts for customer insights.

### 2. Customer Analytics
- Explore the customer dataset.
- Search and filter customer records.
- Analyse customer demographics, services, and subscription details.

### 3. Churn Prediction
- Predict whether a customer is likely to leave.
- Enter customer details through an interactive form.
- Generate machine learning-based predictions.

### 4. Monthly Charges Prediction
- Predict estimated monthly charges.
- Analyse the relationship between customer attributes and charges.

### 5. Model Performance
- Compare classification models.
- Visualize model evaluation metrics.
- Analyse classification and regression performance.

### 6. Cross Validation
- Explore cross-validation results.
- Compare model consistency across validation folds.

### 7. Customer Segmentation
- Apply K-Means clustering.
- Divide customers into four behavioural groups.
- Understand differences in customer characteristics and churn rates.

### 8. Reports
- Generate analytical summaries.
- Export customer and summary data.
- Download reports in supported CSV and JSON formats.

### 9. Settings
- Access application information and configuration options.

## Machine Learning Models

ChurnIQ uses the following machine learning algorithms:

| Task | Algorithm |
|---|---|
| Churn Classification | Logistic Regression |
| Churn Classification | Decision Tree |
| Churn Classification | Random Forest |
| Monthly Charges Prediction | Linear Regression |
| Customer Segmentation | K-Means Clustering |

### Model Evaluation

Classification models are evaluated using:

- Accuracy
- Precision
- Recall
- F1-score

The regression model is evaluated using:

- Mean Absolute Error (MAE)
- Mean Squared Error (MSE)
- Root Mean Squared Error (RMSE)
- R² Score

## Dataset

This project uses the **IBM Telco Customer Churn Dataset**.

- Total customer records: 7,043
- Total attributes: 21
- Target variable for classification: `Churn`
- Target variable for regression: `MonthlyCharges`

The dataset contains customer information such as demographics, subscribed services, contract details, payment methods, tenure, and monthly charges.

## Technology Stack

**Frontend & Application**
- Python
- Streamlit
- Plotly

**Machine Learning & Data Analysis**
- Scikit-learn
- Pandas
- NumPy
- Joblib

**Development Tools**
- Python
- Visual Studio Code
- Git
- GitHub

**Deployment**
- Streamlit Community Cloud

## Project Structure

```text
ChurnIQ/
│
├── streamlit_app.py
├── churniq_core.py
├── requirements.txt
│
├── churniq_pages/
│   ├── dashboard.py
│   ├── customer_analytics.py
│   ├── predictions.py
│   ├── model_performance.py
│   ├── cross_validation.py
│   ├── segmentation.py
│   ├── reports.py
│   ├── settings.py
│   └── common.py
│
├── churniq_models/
│   ├── WA_Fn-UseC_-Telco-Customer-Churn.csv
│   ├── models.joblib
│   ├── cross_validation.py
│   └── cross_validation_results.json
│
├── backend/
│   └── app.py
│
└── README.md
```

## Installation and Setup

Follow these steps to run ChurnIQ locally.

### 1. Clone the repository

```bash
git clone https://github.com/Tanishka4116/ChurnIQ.git
```

### 2. Navigate to the project directory

```bash
cd ChurnIQ
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run streamlit_app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

## Project Objectives

- Apply machine learning concepts to a real-world business problem.
- Understand customer churn patterns using data analytics.
- Build predictive models for classification and regression.
- Perform customer segmentation using unsupervised learning.
- Present analytical results through an interactive dashboard.
- Support data-driven customer retention strategies.

## Future Scope

- Integration with real-time customer databases.
- Advanced churn risk scoring.
- Personalized customer retention recommendations.
- Automated alerts for high-risk customers.
- Integration with cloud-based analytics services.

## Acknowledgements

- IBM for the Telco Customer Churn dataset.
- Scikit-learn for machine learning tools.
- Streamlit for interactive application development.
- Plotly for data visualization.

---

**ChurnIQ – Turning Data into Decisions.**
