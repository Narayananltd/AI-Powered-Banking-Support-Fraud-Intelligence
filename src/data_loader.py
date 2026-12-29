# Module 1: Banking Application Data Loader

from pathlib import Path
import json
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_csv(relative_path):
    """Load a project CSV file."""
    path = PROJECT_ROOT / relative_path

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    return pd.read_csv(path)


def load_json(relative_path):
    """Load a project JSON file."""
    path = PROJECT_ROOT / relative_path

    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {path}")

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_support_data():
    return load_csv(
        "data/processed/support_tickets_cleaned.csv"
    )


def load_transaction_data():
    return load_csv(
        "data/processed/transactions_cleaned.csv"
    )


def load_integrated_support_data():
    return load_csv(
        "data/processed/integrated_support_intelligence.csv"
    )


def load_urgency_data():
    return load_csv(
        "data/processed/support_tickets_with_urgency.csv"
    )


def load_intent_model():
    import joblib

    model_path = (
        PROJECT_ROOT /
        "models/intent_classifier_weighted_lr.joblib"
    )

    if not model_path.exists():
        raise FileNotFoundError(
            f"Intent model not found: {model_path}"
        )

    return joblib.load(model_path)


def load_response_templates():
    return load_json(
        "reports/response_generation/"
        "policy_grounded_response_templates.json"
    )


def load_response_quality():
    return load_csv(
        "reports/response_generation/"
        "normalized_response_quality_evaluation.csv"
    )


def load_compliance_audit():
    return load_csv(
        "reports/response_generation/"
        "corrected_response_compliance_audit.csv"
    )


def load_response_summary():
    return load_json(
        "reports/response_generation/"
        "response_quality_summary.json"
    )


def load_rag_configuration():
    return load_json(
        "vector_store/rag_config.json"
    )


def load_knowledge_chunks():
    return load_json(
        "vector_store/knowledge_chunks.json"
    )


def load_faiss_index():
    import faiss

    index_path = (
        PROJECT_ROOT /
        "vector_store/banking_knowledge.index"
    )

    if not index_path.exists():
        raise FileNotFoundError(
            f"FAISS index not found: {index_path}"
        )

    return faiss.read_index(str(index_path))


def load_eda_report(filename):
    return load_csv(f"reports/eda/{filename}")


def load_all_core_data():
    """Load the three main banking datasets."""

    return {
        "support": load_support_data(),
        "transactions": load_transaction_data(),
        "integrated_support": load_integrated_support_data()
    }
