import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import (
    StratifiedKFold,
    KFold,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
RESULT_PATH = BASE_DIR / "cross_validation_results.json"
RANDOM_STATE = 42
N_SPLITS = 5

NUMERIC_FEATURES = ["SeniorCitizen", "tenure"]
CATEGORICAL_FEATURES = [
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


def make_preprocessor():
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer([
        ("numeric", numeric_pipeline, NUMERIC_FEATURES),
        ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
    ])


def summarize_folds(fold_scores):
    values = np.asarray(fold_scores, dtype=float)
    return {
        "fold_scores": [float(value) for value in values],
        "mean": float(values.mean()),
        "std": float(values.std(ddof=0)),
    }


def clean_folds(scores):
    values = [
        {metric: float(value) for metric, value in fold.items()}
        for fold in scores
    ]
    if not values:
        raise RuntimeError("No cross-validation folds were produced")
    for fold in values:
        if not all(np.isfinite(value) for value in fold.values()):
            raise RuntimeError("A fold produced a NaN or infinite score")
    return values


def run_classification_cv():
    df = pd.read_csv(DATASET_PATH)
    df["Churn"] = df["Churn"].map({"No": 0, "Yes": 1})
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    features = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    X = df[features]
    y = df["Churn"].astype(int)

    X_train, X_holdout, y_train, y_holdout = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            random_state=RANDOM_STATE,
            solver="liblinear",
        ),
        "Decision Tree": DecisionTreeClassifier(
            random_state=RANDOM_STATE,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            random_state=RANDOM_STATE,
            n_jobs=-1,
        ),
    }

    cv = StratifiedKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE,
    )
    results = {}

    for model_name, estimator in models.items():
        fold_scores = []
        for fold_number, (train_index, validation_index) in enumerate(
            cv.split(X_train, y_train),
            start=1,
        ):
            X_fold_train = X_train.iloc[train_index]
            y_fold_train = y_train.iloc[train_index]
            X_fold_validation = X_train.iloc[validation_index]
            y_fold_validation = y_train.iloc[validation_index]

            pipeline = Pipeline([
                ("preprocessor", make_preprocessor()),
                ("model", estimator),
            ])
            pipeline.fit(X_fold_train, y_fold_train)
            predictions = pipeline.predict(X_fold_validation)

            fold_scores.append({
                "accuracy": accuracy_score(y_fold_validation, predictions),
                "precision": precision_score(
                    y_fold_validation,
                    predictions,
                    pos_label=1,
                    zero_division=0,
                ),
                "recall": recall_score(
                    y_fold_validation,
                    predictions,
                    pos_label=1,
                    zero_division=0,
                ),
                "f1": f1_score(
                    y_fold_validation,
                    predictions,
                    pos_label=1,
                    zero_division=0,
                ),
            })

        folds = clean_folds(fold_scores)
        metrics = {
            metric: summarize_folds([fold[metric] for fold in folds])
            for metric in ("accuracy", "precision", "recall", "f1")
        }
        results[model_name] = {
            "model_name": model_name,
            "model_type": "classification",
            "positive_class": "Yes",
            "positive_class_value": 1,
            "n_folds": N_SPLITS,
            "fold_scores": folds,
            "metrics": metrics,
        }

    return results, len(df), len(X_train), len(X_holdout)


def run_regression_cv():
    df = pd.read_csv(DATASET_PATH)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    features = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    X = df[features]
    y = pd.to_numeric(df["MonthlyCharges"], errors="coerce")

    X_train, X_holdout, y_train, y_holdout = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
    )

    cv = KFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE,
    )
    fold_scores = []

    for fold_number, (train_index, validation_index) in enumerate(
        cv.split(X_train),
        start=1,
    ):
        X_fold_train = X_train.iloc[train_index]
        y_fold_train = y_train.iloc[train_index]
        X_fold_validation = X_train.iloc[validation_index]
        y_fold_validation = y_train.iloc[validation_index]

        pipeline = Pipeline([
            ("preprocessor", make_preprocessor()),
            ("model", LinearRegression()),
        ])
        pipeline.fit(X_fold_train, y_fold_train)
        predictions = pipeline.predict(X_fold_validation)

        mse = mean_squared_error(y_fold_validation, predictions)
        fold_scores.append({
            "mae": mean_absolute_error(y_fold_validation, predictions),
            "mse": mse,
            "rmse": float(np.sqrt(mse)),
            "r2": r2_score(y_fold_validation, predictions),
        })

    folds = clean_folds(fold_scores)
    metrics = {
        metric: summarize_folds([fold[metric] for fold in folds])
        for metric in ("mae", "mse", "rmse", "r2")
    }
    return {
        "Linear Regression": {
            "model_name": "Linear Regression",
            "model_type": "regression",
            "n_folds": N_SPLITS,
            "fold_scores": folds,
            "metrics": metrics,
        }
    }, len(df), len(X_train), len(X_holdout)


def main():
    classification, dataset_size, classification_train_size, classification_holdout_size = (
        run_classification_cv()
    )
    regression, _, regression_train_size, regression_holdout_size = run_regression_cv()

    results = {
        "dataset": {
            "name": "WA_Fn-UseC_-Telco-Customer-Churn.csv",
            "size": dataset_size,
            "classification_training_size": classification_train_size,
            "classification_holdout_size": classification_holdout_size,
            "regression_training_size": regression_train_size,
            "regression_holdout_size": regression_holdout_size,
        },
        "cross_validation": {
            "n_folds": N_SPLITS,
            "classification_splitter": "StratifiedKFold",
            "regression_splitter": "KFold",
            "shuffle": True,
            "random_state": RANDOM_STATE,
        },
        "preprocessing": {
            "classification_features": NUMERIC_FEATURES + CATEGORICAL_FEATURES,
            "regression_features": NUMERIC_FEATURES + CATEGORICAL_FEATURES,
            "numeric": "SimpleImputer(median) + StandardScaler",
            "categorical": "SimpleImputer(most_frequent) + OneHotEncoder(handle_unknown='ignore')",
            "target_columns_excluded": [
                "customerID",
                "Churn",
                "MonthlyCharges",
                "TotalCharges",
            ],
            "production_models_unchanged": True,
        },
        "models": {
            **classification,
            **regression,
        },
    }

    with RESULT_PATH.open("w", encoding="utf-8") as result_file:
        json.dump(results, result_file, indent=2, allow_nan=False)

    print(f"Cross-validation results saved to {RESULT_PATH}")
    for model_name, model_result in results["models"].items():
        print(model_name)
        for metric_name, summary in model_result["metrics"].items():
            print(
                f"  {metric_name}: "
                f"{summary['mean']:.6f} +/- {summary['std']:.6f}"
            )


if __name__ == "__main__":
    main()
