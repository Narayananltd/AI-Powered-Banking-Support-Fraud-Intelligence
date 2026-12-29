
from src.intent_service import classify_intent
from src.urgency_service import (
    assess_urgency,
    assign_ticket_priority
)
from src.rag_service import retrieve_with_automatic_routing


MERCHANT_DISPUTE_RULES = [
    "upi payment failed",
    "upi transaction failed",
    "imps transaction failed",
    "neft transaction failed",
    "amount was debited",
    "transaction failed and the amount was debited",
    "imps payment failed",
    "neft payment failed",
    "failed upi",
    "failed imps",
    "failed neft",
    "money was deducted",
    "money was debited",
    "amount was deducted",
    "debited but",
    "merchant charged",
    "charged me twice",
    "charged twice",
    "double charged",
    "duplicate charge",
    "duplicate transaction",
    "duplicate merchant",
    "merchant dispute",
    "chargeback",
    "dispute a transaction",
    "dispute this transaction",
    "dispute the transaction",
    "paid a merchant",
    "payment to merchant"
]


def normalize_query(query):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Please provide a non-empty banking query.")
    return " ".join(query.lower().strip().split())


def determine_support_category(query, predicted_intent):
    normalized = normalize_query(query)

    merchant_match = [
        phrase for phrase in MERCHANT_DISPUTE_RULES
        if phrase in normalized
    ]

    if merchant_match:
        return {
            "category": "Merchant Dispute",
            "category_override_applied": True,
            "override_reason": "Merchant dispute or payment-reversal indicator detected.",
            "matched_category_indicators": merchant_match
        }

    intent_to_category = {
        "Fraud/Unauthorized": "Fraud",
        "Account Access": "Account Access",
        "KYC": "KYC",
        "Loan": "Loan"
    }

    category = intent_to_category.get(predicted_intent)

    if category is None:
        category = "Fraud"

    return {
        "category": category,
        "category_override_applied": False,
        "override_reason": None,
        "matched_category_indicators": []
    }


def build_response_draft(category, urgency_level, evidence):
    if category == "Merchant Dispute":
        opening = (
            "I understand that you are reporting a payment or merchant "
            "transaction concern. Please have the transaction reference, "
            "date, amount, and payment method available for verification."
        )
    elif category == "Fraud":
        opening = (
            "I understand your concern about a potentially unauthorized "
            "transaction. Please do not share your OTP, PIN, CVV, or password."
        )
    elif category == "KYC":
        opening = (
            "I understand that you need assistance with a KYC-related request. "
            "The applicable requirements should be verified against your "
            "account and the bank's current process."
        )
    elif category == "Loan":
        opening = (
            "I understand your loan-related query. Your application details "
            "and current processing status should be verified by an "
            "authorized bank representative."
        )
    else:
        opening = (
            "I understand that you are experiencing an account-access issue. "
            "Please use the bank's verified support channel for identity "
            "verification and account-specific assistance."
        )

    draft = opening

    policy_count = sum(
        1 for item in evidence
        if item.get("source_type") == "policy"
    )

    qa_count = sum(
        1 for item in evidence
        if item.get("source_type") == "qa"
    )

    if policy_count > 0 and qa_count > 0:
        draft += (
            "\n\nRelevant policy passages and Q&A examples are available "
            "for the support agent to review. Customer-specific guidance "
            "must still be verified."
        )
    elif policy_count > 0:
        draft += (
            "\n\nRelevant policy passages are available for the "
            "support agent to review before providing specific guidance. "
            "Customer-specific details require verification."
        )
    elif qa_count > 0:
        draft += (
            "\n\nRelevant Q&A examples are available as supporting "
            "references. They are not a substitute for official policy "
            "confirmation or customer-specific verification."
        )
    else:
        draft += (
            "\n\nNo relevant policy passage or Q&A example was "
            "retrieved. Please refer this query to an authorized support "
            "representative for verification before providing specific guidance."
        )

    if urgency_level in ("Critical", "High"):
        draft += (
            "\n\nThis query has been assigned elevated urgency for "
            "support-team review."
        )

    draft += (
        "\n\nThis is a suggested draft only. No account action, transaction "
        "block, refund, dispute filing, or approval has been performed."
    )

    return draft
def process_support_query(
    query,
    risk_level="Unknown",
    top_k=4,
    candidate_k=30,
    include_qa=False
):
    normalized_query = normalize_query(query)

    # 1. Predict the broad support intent.
    intent_result = classify_intent(normalized_query)

    predicted_intent = intent_result.get("predicted_intent")
    intent_confidence = intent_result.get("confidence", 0.0)
    intent_review = intent_result.get("human_review_required", True)

    # 2. Apply deterministic Merchant Dispute routing before
    #    using the classifier's four available classes.
    category_result = determine_support_category(
        normalized_query,
        predicted_intent
    )

    category = category_result["category"]

    # 3. Assess urgency without inventing a new customer's risk level.
    urgency_result = assess_urgency(
        normalized_query,
        risk_level=risk_level,
        intent_review_required=intent_review
    )

    urgency_level = urgency_result.get("urgency_level", "Normal")
    recommended_escalation = urgency_result.get(
        "recommended_escalation", False
    )

    priority = assign_ticket_priority(
        urgency_level,
        recommended_escalation
    )

    # 4. Retrieve relevant policy and knowledge-base passages.
    rag_result = retrieve_with_automatic_routing(
        query=normalized_query,
        category=category,
        top_k=top_k,
        candidate_k=candidate_k,
        include_qa=(include_qa or category in ("Account Access", "Loan"))
    )

    passages = rag_result.get("results", [])

    evidence = [
        {
            "content": item.get("content"),
            "source_file": item.get("source_file"),
            "section_title": item.get("section_title"),
            "source_type": item.get("source_type"),
            "category": item.get("category"),
            "similarity": item.get("similarity")
        }
        for item in passages
    ]

    policy_evidence = [
        item for item in evidence
        if item.get("source_type") == "policy"
    ]

    qa_evidence = [
        item for item in evidence
        if item.get("source_type") == "qa"
    ]

    # 5. Determine whether a human must review the case.
    review_reasons = []

    if intent_review:
        review_reasons.append("Intent classifier requires human review.")

    if category_result["category_override_applied"]:
        review_reasons.append(
            "Deterministic Merchant Dispute routing was applied; "
            "verify the payment context."
        )

    if urgency_level in ("Critical", "High"):
        review_reasons.append(
            f"Elevated urgency detected: {urgency_level}."
        )

    if not evidence:
        review_reasons.append("No knowledge-base evidence was retrieved.")

    if not policy_evidence:
        review_reasons.append(
            "No official policy passage was retrieved."
        )

    if category == "Account Access":
        review_reasons.append(
            "Account Access guidance requires human verification "
            "because dedicated policy coverage is limited."
        )

    loan_status_indicators = (
        "application status",
        "loan status",
        "check my home loan",
        "check my loan",
        "track my loan",
        "track my application",
        "where is my application",
        "progress of my loan",
        "status of my application",
    )

    if (
        category == "Loan"
        and any(
            phrase in normalized_query.casefold()
            for phrase in loan_status_indicators
        )
    ):
        review_reasons.append(
            "Customer-specific loan application status requires "
            "verification by an authorized bank representative."
        )

    if rag_result.get("missing_sections_after_fallback"):
        review_reasons.append(
            "One or more recommended policy sections remain missing."
        )

    if rag_result.get("fallback_used"):
        review_reasons.append(
            "RAG fallback retrieval was activated."
        )

    human_review_required = bool(review_reasons)

    # 6. Prepare a conservative, evidence-aware response draft.
    response_draft = build_response_draft(
        category,
        urgency_level,
        evidence
    )

    return {
        "query": query,
        "predicted_intent": predicted_intent,
        "intent_confidence": intent_confidence,
        "intent_confidence_percent": intent_result.get(
            "confidence_percent"
        ),
        "intent_review_required": intent_review,
        "category": category,
        "category_override_applied": category_result[
            "category_override_applied"
        ],
        "category_override_reason": category_result["override_reason"],
        "matched_category_indicators": category_result[
            "matched_category_indicators"
        ],
        "risk_level_input": risk_level,
        "urgency_level": urgency_level,
        "matched_urgency_indicators": urgency_result.get(
            "matched_indicators", []
        ),
        "recommended_escalation": recommended_escalation,
        "priority": priority,
        "retrieved_sections": [
            item.get("section_title") for item in passages
        ],
        "evidence": evidence,
        "policy_evidence_count": len(policy_evidence),
        "qa_evidence_count": len(qa_evidence),
        "routing_mode": rag_result.get("routing_mode"),
        "fallback_used": rag_result.get("fallback_used"),
        "missing_sections": rag_result.get(
            "missing_sections_after_fallback", []
        ),
        "response_draft": response_draft,
        "human_review_required": human_review_required,
        "review_reasons": review_reasons,
        "advisory_only": True
    }
