# Banking Intelligence Service: Urgency Detection

import re


CRITICAL_RULES = {
    "unauthorized_transaction": [
        r"didn't make",
        r"did not make",
        r"didn't shop",
        r"did not shop",
        r"without my consent",
        r"without my knowledge",
        r"not authorized",
        r"unauthorized",
        r"not mine"
    ],
    "suspicious_account_activity": [
        r"multiple .*transactions",
        r"atm withdrawal.*but i'm in",
        r"otp.*never requested",
        r"otp.*did not request",
        r"otp.*didn't request"
    ]
}


HIGH_RULES = {
    "unknown_merchant": [
        r"unknown merchant",
        r"unrecognized merchant",
        r"unfamiliar merchant"
    ],
    "duplicate_charge": [
        r"duplicate charge",
        r"charged twice",
        r"double charged"
    ],
    "unauthorized_subscription": [
        r"never signed up",
        r"didn't subscribe",
        r"did not subscribe",
        r"subscription.*without my consent"
    ],
    "financial_hardship": [
        r"job loss",
        r"lost my job",
        r"financial hardship",
        r"cannot afford.*emi"
    ]
}


def detect_banking_urgency(query):
    """
    Detect urgency using the refined project keyword rules.

    Returns urgency level and matched indicators.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Please provide a valid banking query.")

    text = query.lower()
    matched_indicators = []

    for rule_name, patterns in CRITICAL_RULES.items():

        if any(re.search(pattern, text) for pattern in patterns):
            matched_indicators.append(rule_name)

    for rule_name, patterns in HIGH_RULES.items():

        if any(re.search(pattern, text) for pattern in patterns):
            matched_indicators.append(rule_name)

    if any(rule in matched_indicators for rule in CRITICAL_RULES):
        urgency = "Critical"

    elif matched_indicators:
        urgency = "High"

    else:
        urgency = "Normal"

    return {
        "urgency_level": urgency,
        "matched_indicators": matched_indicators
    }


def assign_ticket_priority(urgency, recommended_escalation):
    """
    Assign operational priority using the original project rules.
    """

    if urgency == "Critical":
        return "P1 - Critical"

    if urgency == "High":
        return "P2 - High"

    if recommended_escalation:
        return "P3 - Review"

    return "P4 - Normal"


def recommend_escalation(urgency, risk_level, intent_review_required):
    """
    Preserve the original project escalation recommendation.
    """

    return bool(
        urgency == "Critical"
        or str(risk_level).strip().lower() == "high"
        or intent_review_required
    )


def assess_urgency(query, risk_level="Low", intent_review_required=False):
    """
    Perform complete urgency, escalation and priority assessment.
    """

    urgency_result = detect_banking_urgency(query)

    urgency = urgency_result["urgency_level"]

    escalation = recommend_escalation(
        urgency=urgency,
        risk_level=risk_level,
        intent_review_required=intent_review_required
    )

    priority = assign_ticket_priority(
        urgency=urgency,
        recommended_escalation=escalation
    )

    return {
        **urgency_result,
        "recommended_escalation": escalation,
        "operational_priority": priority
    }
