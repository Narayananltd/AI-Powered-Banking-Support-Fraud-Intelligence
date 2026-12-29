# AI-Powered Banking Support & Fraud Intelligence System using NLP + RAG

## 1. Project Overview

The **AI-Powered Banking Support & Fraud Intelligence System using NLP + RAG** is an intelligent banking support application designed to assist customer support teams by automating support query classification, retrieving relevant banking policy information, identifying potential fraud indicators, and generating policy-grounded response drafts.

The system combines Natural Language Processing (NLP), Retrieval-Augmented Generation (RAG), machine learning, and rule-based fraud intelligence to support faster and more consistent customer service.

It operates in **advisory mode**. It assists human agents but does not independently perform banking transactions or customer account operations.

All datasets used in this project are synthetic and contain no real customer information.

## 2. Project Objectives

- Classify customer support queries into relevant banking categories.
- Identify customer intent using NLP and machine learning.
- Retrieve relevant banking policies and knowledge-base information.
- Generate suggested customer response drafts using retrieved evidence.
- Identify potential fraud indicators from transaction records.
- Assess ticket urgency and recommend escalation.
- Identify cases requiring human review.
- Provide an interactive dashboard for support intelligence and evaluation.

## 3. Key Features

### Customer Support Classification
- NLP-based customer query classification.
- Intent prediction using TF-IDF and Logistic Regression.
- Prediction confidence assessment.
- Human-review safeguards for uncertain predictions.

### RAG-Based Knowledge Retrieval
- Policy document processing and section-aware chunking.
- Semantic embeddings using Sentence Transformers.
- FAISS vector similarity search.
- Retrieval of relevant policy passages and Q&A examples.
- Evidence-based support response generation.

### Fraud Intelligence
- Transaction-level fraud indicators.
- Identification of unusual transaction patterns.
- Analysis of transaction velocity, geographic anomalies and high-value transactions.
- Fraud risk information based on synthetic transaction data.

### Urgency and Escalation
- Normal, High and Critical urgency classification.
- Ticket priority assignment.
- Recommended escalation.
- Human-review identification.

### Policy-Grounded Response Review
- Suggested customer response drafts.
- Retrieved evidence displayed for agent review.
- Separate handling of policy passages and Q&A examples.
- Advisory-mode disclaimers and human-review safeguards.

### Interactive Streamlit Dashboard
- Support intelligence and response review.
- Model and system evaluation.
- Fraud intelligence and transaction analysis.
- Visual presentation of evaluation statistics.

## 4. System Architecture

The system follows an integrated workflow:

```text
Customer Support Query
          |
          v
   Text Preprocessing
          |
          v
   Intent Classification
   (TF-IDF + Logistic Regression)
          |
          v
   Urgency & Priority Assessment
          |
          v
   RAG Knowledge Retrieval
   (Sentence Transformers + FAISS)
          |
          v
   Policy & Q&A Evidence
          |
          v
   Policy-Grounded Response Draft
          |
          v
   Human Review & Escalation
          |
          v
   Streamlit Dashboard
```

The fraud intelligence component separately analyzes transaction records using available transaction indicators and rule-based flags.

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| Scikit-learn | Machine learning and evaluation |
| TF-IDF | Text feature extraction |
| Logistic Regression | Intent classification |
| Sentence Transformers | Semantic text embeddings |
| all-MiniLM-L6-v2 | Embedding model |
| FAISS | Vector similarity search |
| Streamlit | Interactive dashboard |
| Matplotlib / Seaborn | Data visualization |

## 6. Dataset Documentation

The project uses synthetic banking support and transaction datasets.

### 6.1 Support Tickets — `01_support_tickets.csv`

**Records:** 200

Contains customer support ticket history across four categories:

- Fraud/Unauthorized
- Loan
- KYC
- Account Access

Important columns:

| Column | Description |
|---|---|
| ticket_id | Unique ticket identifier |
| date_created | Date ticket was raised |
| customer_id | Anonymized customer identifier |
| channel | Customer contact channel |
| category | Support category |
| sub_category | Specific issue description |
| query_text | Customer query |
| sentiment | Customer emotional state |
| risk_level | High / Medium / Low |
| resolution_text | Agent resolution |
| resolution_time_minutes | Resolution time |
| resolved_by | Resolving agent or automation |
| customer_satisfaction | Rating from 1 to 5 |
| escalated | Historical escalation status |

**Use:** Intent classification, support analysis and urgency assessment.

### 6.2 Transactions — `02_transactions.csv`

**Records:** 2,000

Contains synthetic banking transaction records with fraud labels.

Important columns:

| Column | Description |
|---|---|
| transaction_id | Unique transaction identifier |
| account_id | Anonymized account identifier |
| timestamp | Transaction date and time |
| amount_inr | Transaction amount |
| merchant_name | Merchant name |
| merchant_category | Merchant business type |
| transaction_type | UPI / Debit Card / Credit Card / Net Banking / ATM |
| city | Transaction location |
| hour_of_day | Transaction hour |
| day_of_week | Transaction weekday |
| is_international | International transaction indicator |
| velocity_flag | Unusual transaction frequency indicator |
| geo_anomaly_flag | Geographic anomaly indicator |
| high_amount_flag | High transaction amount indicator |
| fraud_label | 1 = Fraud, 0 = Legitimate |
| fraud_reason | Reason associated with fraud cases |

**Fraud-labeled records:** 244 out of 2,000 (12.2%).

**Use:** Fraud indicator analysis and transaction risk exploration.

### 6.3 Q&A Knowledge Base — `04_qa_pairs.json`

**Records:** 20

Contains structured banking support question-and-answer examples.

Fields include:

- id
- category
- question
- answer
- policy_ref
- risk_level
- suggested_action

**Use:** RAG knowledge retrieval and evaluation examples.

### 6.4 Banking Policy Documents

The knowledge base includes:

**`fraud_handling_policy.txt`**
- Customer liability framework.
- Fraud risk classification.
- SLA timelines.
- Chargeback process.
- Regulatory compliance requirements.

**`kyc_policy.txt`**
- KYC and AML requirements.
- Document requirements.
- V-CIP process.
- Periodic review schedules.
- Account restriction rules.

**`loan_processing_policy.txt`**
- Loan eligibility criteria.
- Documentation requirements.
- Processing timelines.
- Interest rate information.
- Foreclosure rules.

**`refund_dispute_policy.txt`**
- Auto-reversal timelines.
- Merchant dispute handling.
- Customer compensation.
- Escalation procedures.

## 7. NLP and Intent Classification

Customer queries are converted into numerical text features using TF-IDF.

A Logistic Regression classifier predicts the relevant support intent.

The trained model is saved as:

`models/intent_classifier_weighted_lr.joblib`

The model uses a 477-feature TF-IDF vocabulary.

The evaluation uses grouped cross-validation to reduce the risk of similar or repeated queries appearing across training and validation groups.

## 8. Retrieval-Augmented Generation (RAG)

The RAG pipeline retrieves relevant banking knowledge to support response drafting.

### Implementation

1. Load banking policy documents and Q&A examples.
2. Split policy documents into section-aware chunks.
3. Generate semantic embeddings using `all-MiniLM-L6-v2`.
4. Store and search embeddings using FAISS.
5. Retrieve relevant evidence for incoming customer queries.
6. Use the retrieved information to prepare suggested responses.
7. Present evidence and review requirements to the support agent.

### Knowledge Base Statistics

| Component | Count |
|---|---:|
| Policy chunks | 35 |
| Q&A chunks | 20 |
| Total knowledge chunks | 55 |
| Embedding dimensions | 384 |

The vector index uses FAISS `IndexFlatIP`.

## 9. Fraud Intelligence

The fraud intelligence component analyzes synthetic transaction records using available indicators, including:

- Unusual transaction velocity.
- Geographic anomalies.
- High transaction amounts.
- International transaction indicators.

The dataset contains 244 fraud-labeled records and 1,756 non-fraud-labeled records.

**Important:** The current implementation uses transaction indicators and rule-based flags. It does not claim to provide a trained or independently validated fraud prediction model.

## 10. Model & System Evaluation

The dashboard includes a combined Model & System Evaluation section.

### 10.1 Intent Classification

| Metric | Result |
|---|---:|
| Group CV Accuracy | 67.5% |
| Macro F1-Score | 0.671 |

These values represent grouped cross-validation results, not training-set accuracy.

### 10.2 RAG Evaluation

| Metric | Result |
|---|---:|
| Successful Test Scenarios | 5 / 5 |
| Top-5 Policy Coverage | 100% |

These results apply to the five controlled retrieval evaluation scenarios and should not be interpreted as universal retrieval accuracy.

### 10.3 Fraud Intelligence

| Metric | Result |
|---|---:|
| Total Transactions | 2,000 |
| Fraud-Labeled Transactions | 244 |
| Non-Fraud-Labeled Transactions | 1,756 |

### 10.4 Urgency Classification

| Urgency | Tickets |
|---|---:|
| Normal | 145 |
| High | 20 |
| Critical | 35 |

Based on the 200 processed support tickets.

### 10.5 Escalation and Human Review

| Metric | Result |
|---|---:|
| Recommended Escalations | 50 |
| Human Review Required | 25 |

These figures are based on the integrated support intelligence results.

## 11. Project Folder Structure

```text
AI_Powered_Banking_Support_Fraud_Intelligence/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── models/
│   └── intent_classifier_weighted_lr.joblib
│
├── vector_store/
│   ├── banking_knowledge.index
│   ├── knowledge_chunks.json
│   └── rag_config.json
│
├── src/
│   ├── rag_service.py
│   └── support_workflow.py
│
├── dashboard/
│   └── app.py
│
├── notebooks/
│
├── README.md
└── requirements.txt
```

Additional files and evaluation reports may be present in the project directory.

## 12. Installation and Execution

### Prerequisites

- Python 3.13
- pip
- Visual Studio Code or Jupyter Notebook

### Step 1: Navigate to the project directory

```bash
cd C:\Users\Dell\Documents\AI_Powered_Banking_Support_Fraud_Intelligence
```

### Step 2: Activate the virtual environment

Windows:

```bash
.venv313\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Launch the Streamlit dashboard

```bash
streamlit run dashboard/app.py
```

Open the local URL displayed in the terminal, normally:

`http://localhost:8501`

Ensure that the trained model, vector index and required configuration files are available before launching the application.

## 13. Limitations

- The datasets are synthetic and do not represent real banking operations.
- Intent classification performance depends on the training data and query patterns.
- RAG retrieval quality depends on policy coverage and evidence relevance.
- Fraud intelligence currently relies on rule-based indicators rather than a trained fraud prediction model.
- Human verification is required for uncertain or high-risk cases.
- Evaluation results are based on the available datasets and controlled test scenarios.
- The system is not independently certified or approved for production banking use.
- The application does not execute banking transactions or perform account operations.

## 14. Future Enhancements

- Expand the customer support dataset with more diverse real-world-style synthetic queries.
- Improve intent classification using larger and more varied training data.
- Expand banking policy coverage and retrieval evaluation scenarios.
- Develop and independently evaluate a dedicated fraud prediction model.
- Introduce automated regression testing and dynamically generated evaluation reports.
- Improve response quality assessment and human feedback integration.
- Explore secure integration with banking support systems.

## 15. Disclaimer

This project is developed for educational, demonstration and research purposes.

It is an advisory support system and does not independently block cards, freeze accounts, process refunds, approve loans, reset passwords or execute financial transactions.

All customer records and transaction data used in the project are synthetic.

## 16. Author

**Project:** AI-Powered Banking Support & Fraud Intelligence System using NLP + RAG

**Domain:** Artificial Intelligence, Machine Learning, Natural Language Processing and Banking Analytics
