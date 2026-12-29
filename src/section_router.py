def normalize_category(category):
    """Normalize supported banking categories."""

    if not category:
        return None

    value = str(category).strip().casefold()

    aliases = {
        "fraud": "fraud",
        "fraud/unauthorized": "fraud",
        "fraud_handling": "fraud",
        "account access": "account access",
        "kyc": "kyc",
        "loan": "loan",
        "loan_processing": "loan",
        "merchant dispute": "merchant dispute",
        "refund_dispute": "merchant dispute"
    }

    return aliases.get(value, value)


SECTION_RULES = {'fraud': [(['report',
             'unauthorized',
             'unrecognized transaction',
             'not made',
             'stolen',
             'block card',
             'card block',
             'report fraud',
             'fraudulent transaction'],
            ['3. CUSTOMER REPORTING PROCESS']),
           (['response time',
             'response sla',
             'how quickly',
             'when will the bank respond',
             'bank respond',
             'response timeline',
             'acknowledgement',
             'acknowledgment',
             'within how long',
             'bank response'],
            ['4. BANK RESPONSE SLA']),
           (['risk level', 'risk classification', 'high risk', 'medium risk', 'low risk'],
            ['5. RISK CLASSIFICATION']),
           (['mandatory action',
             'high-risk action',
             'immediate action',
             'block account',
             'actions are required',
             'what actions',
             'required actions'],
            ['6. MANDATORY ACTIONS FOR HIGH-RISK CASES']),
           (['chargeback', 'dispute reversal', 'card payment dispute'], ['7. CHARGEBACK PROCESS']),
           (['customer update', 'communication', 'status update', 'customer notification'],
            ['8. CUSTOMER COMMUNICATION STANDARDS']),
           (['definition', 'meaning of fraud', 'what is unauthorized'], ['2. DEFINITIONS'])],
 'kyc': [(['document',
           'proof of identity',
           'identity proof',
           'address proof',
           'officially valid document',
           'ovd'],
          ['2. CUSTOMER IDENTIFICATION REQUIREMENTS']),
         (['kyc category',
           'kyc categories',
           'different kyc categories',
           'types of kyc',
           'simplified kyc',
           'full kyc',
           'enhanced due diligence',
           'edd'],
          ['3. KYC CATEGORIES']),
         (['periodic kyc', 'kyc update', 'update kyc', 're-kyc', 'rekyc', 'review kyc'],
          ['4. PERIODIC KYC REVIEW']),
         (['video kyc', 'v-cip', 'vcip', 'video identification'],
          ['5. VIDEO-BASED CUSTOMER IDENTIFICATION PROCESS (V-CIP)']),
         (['customer rights', 'update at branch', 'appeal'], ['7. CUSTOMER RIGHTS']),
         (['non-compliance', 'kyc restriction', 'account freeze', 'account closure'],
          ['6. CONSEQUENCES OF NON-COMPLIANCE']),
         (['regulatory framework', 'regulation', 'regulatory requirement'],
          ['1. REGULATORY FRAMEWORK']),
         (['staff obligation', 'employee responsibility'], ['8. STAFF OBLIGATIONS'])],
 'loan': [(['processing time',
            'how long',
            'processing timeline',
            'loan application time',
            'approval time'],
           ['4. PROCESSING TIMELINE']),
          (['document', 'documents required', 'document checklist', 'paperwork'],
           ['3. DOCUMENT CHECKLIST']),
          (['eligibility', 'eligible', 'qualify for loan', 'qualification criteria'],
           ['2. ELIGIBILITY CRITERIA']),
          (['interest rate', 'interest rates', 'loan rate', 'emi rate'],
           ['5. INTEREST RATES (Indicative, subject to RBI policy)']),
          (['rejected', 'rejection', 'loan declined', 'reason for rejection'],
           ['6. REJECTION REASONS & CUSTOMER COMMUNICATION']),
          (['foreclosure', 'part-prepayment', 'prepayment', 'early repayment'],
           ['7. FORECLOSURE & PART-PREPAYMENT']),
          (['grievance', 'complaint about loan', 'loan complaint'], ['8. GRIEVANCE REDRESSAL']),
          (['loan product', 'types of loan', 'loan categories'], ['1. LOAN PRODUCT CATEGORIES'])],
 'merchant dispute': [(['auto reversal',
                        'automatic reversal',
                        'refund timeline',
                        'refund time',
                        'when will refund',
                        'failed transaction',
                        'reversal timeline',
                        'money debited',
                        'debited but',
                        'payment failed',
                        'upi payment failed',
                        'upi transaction failed',
                        'imps transaction failed',
                        'neft transaction failed',
                        'amount was debited',
                        'transaction failed and the amount was debited',
                        'failed upi',
                        'failed card',
                        'card transaction reversal',
                        'money was deducted',
                        'money was debited',
                        'amount deducted',
                        'account was debited',
                        'debited from my account',
                        'cash not dispensed',
                        'cash not received',
                        'atm did not dispense',
                        'atm cash',
                        'when will i get it back',
                        'reversal take',
                        'transaction reversal',
                        'failed payment',
                        'upi failed',
                        'imps failed',
                        'neft failed'],
                       ['2. AUTO-REVERSAL TIMELINES (RBI Mandate)']),
                      (['merchant dispute',
                        'chargeback',
                        'duplicate transaction',
                        'merchant transaction',
                        'wrong merchant',
                        'dispute transaction',
                        'paid a merchant',
                        'how can i dispute',
                        'how do i dispute',
                        'dispute it',
                        'debit card',
                        'transaction made with',
                        'card payment dispute',
                        'merchant payment',
                        'payment to merchant',
                        'dispute a transaction',
                        "want to dispute",
            "charged twice",
            "charged me twice",
            "double charged",
            "charged two times",
            "duplicate charge",
                        'charge disputed'],
                       ['3. MERCHANT DISPUTE PROCESS']),
                      (['refund mode', 'refund method', 'refund credited', 'where refund'],
                       ['4. REFUND MODES']),
                      (['escalation', 'escalate', 'complaint escalation'],
                       ['5. ESCALATION MATRIX']),
                      (['compensation', 'compensate', 'penalty', 'delay compensation'],
                       ['6. CUSTOMER COMPENSATION']),
                      (['scope of dispute', 'types of dispute', 'what disputes are covered'],
                       ['1. SCOPE'])]}

def recommend_policy_sections(query, category):
    """
    Recommend exact policy section titles based on query keywords.

    Returns:
        list: Matching section titles.
        None: No confident route; use unrestricted retrieval.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Please provide a valid query.")

    normalized_category = normalize_category(category)

    # Account Access has no official policy document in this knowledge base.
    if normalized_category == "account access":
        return None

    if normalized_category not in SECTION_RULES:
        return None

    query_text = " ".join(query.casefold().split())

    matched_sections = []

    for keywords, sections in SECTION_RULES[normalized_category]:
        if any(keyword in query_text for keyword in keywords):
            for section in sections:
                if section not in matched_sections:
                    matched_sections.append(section)

    return matched_sections if matched_sections else None

