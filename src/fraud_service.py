# Module 3: Banking Fraud Intelligence Service

import pandas as pd

from src.data_loader import load_transaction_data


def _to_boolean(series):
    """Convert common Yes/No and boolean values into boolean indicators."""
    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .isin(["yes", "true", "1", "y"])
    )


def get_fraud_overview():
    """
    Summarize historical transaction fraud labels and
    existing transaction risk indicators.
    """
    df = load_transaction_data()

    total_transactions = len(df)

    fraud_count = int((df["fraud_label"] == 1).sum())
    non_fraud_count = int((df["fraud_label"] == 0).sum())

    fraud_rate = (
        round(fraud_count / total_transactions * 100, 2)
        if total_transactions else 0
    )

    overview = {
        "total_transactions": total_transactions,
        "historical_fraud_count": fraud_count,
        "historical_non_fraud_count": non_fraud_count,
        "historical_fraud_rate_percent": fraud_rate,
        "average_transaction_amount": round(
            float(df["amount_inr"].mean()), 2
        ),
        "average_historical_fraud_amount": round(
            float(df.loc[df["fraud_label"] == 1, "amount_inr"].mean()), 2
        ) if fraud_count else 0
    }

    indicator_columns = [
        "velocity_flag",
        "geo_anomaly_flag",
        "high_amount_flag"
    ]

    for column in indicator_columns:
        if column in df.columns:
            overview[column + "_count"] = int(
                _to_boolean(df[column]).sum()
            )

    return overview


def get_flagged_transactions(limit=20):
    """
    Return transactions with one or more existing risk indicators.

    These are indicator-based flags, not model predictions.
    """
    df = load_transaction_data().copy()

    indicator_columns = [
        "velocity_flag",
        "geo_anomaly_flag",
        "high_amount_flag"
    ]

    available_columns = [
        column for column in indicator_columns
        if column in df.columns
    ]

    if not available_columns:
        return pd.DataFrame()

    for column in available_columns:
        df[column + "_bool"] = _to_boolean(df[column])

    boolean_columns = [
        column + "_bool" for column in available_columns
    ]

    df["indicator_count"] = df[boolean_columns].sum(axis=1)

    flagged = df[df["indicator_count"] > 0].copy()

    flagged["risk_indicator_status"] = "Review Recommended"

    sort_columns = ["indicator_count"]

    if "amount_inr" in flagged.columns:
        sort_columns.append("amount_inr")

    flagged = flagged.sort_values(
        sort_columns,
        ascending=[False] * len(sort_columns)
    )

    return flagged.head(limit).reset_index(drop=True)
