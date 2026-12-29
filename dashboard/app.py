
import sys
import json
from pathlib import Path

import streamlit as st

# Resolve project directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# Page configuration
st.set_page_config(
    page_title="Banking Support & Fraud Intelligence",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Dashboard styling
st.markdown("""
<style>
    .main-title {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }

    .sub-title {
        color: #808080;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }

    .section-heading {
        font-size: 1.3rem;
        font-weight: 600;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)


# Sidebar navigation
st.sidebar.title("🏦 Banking Intelligence")

st.sidebar.caption(
    "AI-Powered Banking Support & Fraud Intelligence System"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Customer Support",
        "Fraud Intelligence",
        "RAG Knowledge Base",
        "Response Review",
        "Model Evaluation"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Project: NLP + Retrieval-Augmented Generation")
st.sidebar.caption("Mode: Advisory / Human Review")


# Main application pages
if page == "Overview":

    st.markdown(
        '<div class="main-title">Banking Intelligence Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-title">'
        'AI-assisted customer support, fraud intelligence and policy-grounded retrieval'
        '</div>',
        unsafe_allow_html=True
    )

    st.success("Dashboard application initialized successfully.")

    st.markdown("### System Modules")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info(
            "**Customer Support**\n\n"
            "Intent classification, urgency assessment and support routing."
        )

    with col2:
        st.info(
            "**Fraud Intelligence**\n\n"
            "Historical fraud analysis and indicator-based transaction flagging."
        )

    with col3:
        st.info(
            "**Knowledge Retrieval**\n\n"
            "Policy and Q&A retrieval using the RAG knowledge base."
        )

    st.markdown("### Application Architecture")

    st.code(
        """
Customer Query
      |
      v
Intent Classification
      |
      v
Support Category Routing
      |
      v
Urgency & Priority Assessment
      |
      v
RAG Knowledge Retrieval
      |
      v
Evidence-Based Response Draft
      |
      v
Human Review
        """,
        language="text"
    )

    st.warning(
        "This system provides decision-support recommendations. "
        "It does not independently block transactions, process refunds, "
        "approve loans or execute account actions."
    )

    st.caption(
        "Fraud intelligence currently uses historical data and "
        "indicator-based flagging; it is not live fraud detection."
    )


elif page == "Customer Support":

    from src import support_workflow

    st.title("Customer Support Intelligence")
    st.caption(
        "Process banking queries using intent classification, "
        "urgency assessment and policy-grounded RAG retrieval."
    )

    st.markdown("### Submit Customer Query")

    with st.form("customer_support_form"):

        customer_query = st.text_area(
            "Customer banking query",
            placeholder=(
                "Example: I see a transaction I did not make."
            ),
            height=120
        )

        risk_level = st.selectbox(
            "Known customer risk level",
            ["Unknown", "Low", "Medium", "High"],
            index=0
        )

        include_qa = st.checkbox(
            "Include Q&A knowledge-base evidence",
            value=False
        )

        submitted = st.form_submit_button(
            "Analyze Customer Query",
            type="primary",
            use_container_width=True
        )

    if submitted:

        if not customer_query.strip():

            st.error("Please enter a banking query.")

        else:

            try:

                with st.spinner(
                    "Analyzing query and retrieving banking knowledge..."
                ):

                    result = support_workflow.process_support_query(
                        query=customer_query,
                        risk_level=risk_level,
                        include_qa=include_qa
                    )

                st.session_state["banking_support_result"] = result

            except Exception as error:

                st.error(
                    f"Unable to process the query: {type(error).__name__}: {error}"
                )

    result = st.session_state.get("banking_support_result")

    if result:

        st.divider()

        st.markdown("## Customer Query Assessment")

        st.write("**Query:**", result["query"])

        if result["human_review_required"]:
            st.warning("Human review required before customer-facing action.")
        else:
            st.info("No additional human-review trigger was identified.")

        if result["advisory_only"]:
            st.caption(
                "Advisory mode: this workflow generates recommendations "
                "and does not execute banking actions."
            )

        st.markdown("### Classification and Priority")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Support Category",
                result["category"]
            )

        with col2:
            st.metric(
                "Predicted Intent",
                result["predicted_intent"]
            )

        with col3:
            st.metric(
                "Urgency",
                result["urgency_level"]
            )

        with col4:
            st.metric(
                "Priority",
                result["priority"]
            )

        col5, col6, col7 = st.columns(3)

        with col5:
            st.metric(
                "Intent Confidence",
                f'{result["intent_confidence_percent"]:.2f}%'
            )

        with col6:
            st.metric(
                "Policy Evidence",
                result["policy_evidence_count"]
            )

        with col7:
            st.metric(
                "Q&A Evidence",
                result["qa_evidence_count"]
            )

        st.markdown("### Escalation and Review")

        st.write(
            "**Recommended escalation:**",
            "Yes" if result["recommended_escalation"] else "No"
        )

        st.write(
            "**Intent review required:**",
            "Yes" if result["intent_review_required"] else "No"
        )

        if result["review_reasons"]:

            st.markdown("**Human-review reasons:**")

            for reason in result["review_reasons"]:
                st.warning(reason)

        if result["matched_urgency_indicators"]:

            st.markdown("**Matched urgency indicators:**")

            for indicator in result["matched_urgency_indicators"]:
                st.write(f"- {indicator}")

        if result["category_override_applied"]:

            st.info(
                "Category override: "
                + str(result["category_override_reason"])
            )

        st.markdown("### RAG Retrieval Summary")

        rag_col1, rag_col2, rag_col3 = st.columns(3)

        with rag_col1:
            st.metric(
                "Retrieved Passages",
                len(result["evidence"])
            )

        with rag_col2:
            st.metric(
                "Routing Mode",
                result["routing_mode"]
            )

        with rag_col3:
            st.metric(
                "Fallback Used",
                "Yes" if result["fallback_used"] else "No"
            )

        if result["retrieved_sections"]:

            st.write("**Retrieved policy sections:**")

            for section in result["retrieved_sections"]:
                st.write(f"- {section}")

        if result["missing_sections"]:

            st.warning(
                "Recommended sections not retrieved: "
                + ", ".join(result["missing_sections"])
            )

        st.markdown("### Retrieved Knowledge Evidence")

        if result["evidence"]:

            for index, item in enumerate(result["evidence"], start=1):

                metadata = item.get("metadata") or {}

                source_type = (
                    item.get("source_type")
                    or metadata.get("source_type")
                    or "unknown"
                )

                section = (
                    item.get("section_title")
                    or metadata.get("section_title")
                )

                if not section:
                    category_label = (
                        item.get("category")
                        or metadata.get("category")
                        or "General"
                    )
                    if source_type == "qa":
                        section = f"Q&A Example — {category_label}"
                    elif source_type == "policy":
                        section = f"Policy Passage — {category_label}"
                    else:
                        section = f"Retrieved Evidence — {category_label}"

                source_file = item.get("source_file") or "Unknown source"
                similarity = item.get("similarity")

                if isinstance(similarity, (int, float)):
                    similarity_label = f"{similarity:.4f}"
                else:
                    similarity_label = "Not available"

                with st.expander(
                    f"Evidence {index}: {section} ({source_type})"
                ):

                    st.write("**Source file:**", source_file)
                    st.write("**Source type:**", source_type)
                    st.write("**Section:**", section)
                    st.write("**Similarity:**", similarity_label)

                    st.text("Retrieved passage:")
                    st.text(item.get("content", ""))

        else:

            st.info("No knowledge-base evidence was retrieved.")

        st.markdown("### Suggested Customer Response")

        st.text_area(
            "Response draft — requires human review",
            value=result["response_draft"],
            height=260,
            disabled=True
        )

        st.warning(
            "This is a suggested draft only. No account action, "
            "transaction block, refund, dispute filing or approval "
            "has been performed."
        )

elif page == "Fraud Intelligence":

    import pandas as pd
    from src import fraud_service

    st.title("Fraud Intelligence")
    st.caption(
        "Historical transaction analysis and indicator-based "
        "fraud review recommendations."
    )

    try:

        overview = fraud_service.get_fraud_overview()

        st.markdown("### Historical Transaction Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Transactions",
                f'{overview["total_transactions"]:,}'
            )

        with col2:
            st.metric(
                "Historical Fraud",
                f'{overview["historical_fraud_count"]:,}'
            )

        with col3:
            st.metric(
                "Historical Non-Fraud",
                f'{overview["historical_non_fraud_count"]:,}'
            )

        with col4:
            st.metric(
                "Historical Fraud Rate",
                f'{overview["historical_fraud_rate_percent"]:.2f}%'
            )

        st.markdown("### Transaction Amount Analysis")

        col5, col6 = st.columns(2)

        with col5:
            st.metric(
                "Average Transaction Amount",
                f'₹{overview["average_transaction_amount"]:,.2f}'
            )

        with col6:
            st.metric(
                "Average Historical Fraud Amount",
                f'₹{overview["average_historical_fraud_amount"]:,.2f}'
            )

        st.markdown("### Historical Fraud Distribution")

        distribution = pd.DataFrame({
            "Transaction Type": [
                "Historical Non-Fraud",
                "Historical Fraud"
            ],
            "Transactions": [
                overview["historical_non_fraud_count"],
                overview["historical_fraud_count"]
            ]
        })

        st.bar_chart(
            distribution.set_index("Transaction Type")
        )

        st.markdown("### Transaction Risk Indicators")

        indicator_col1, indicator_col2, indicator_col3 = st.columns(3)

        with indicator_col1:
            st.metric(
                "Velocity Flags",
                f'{overview["velocity_flag_count"]:,}'
            )

        with indicator_col2:
            st.metric(
                "Geographical Anomaly Flags",
                f'{overview["geo_anomaly_flag_count"]:,}'
            )

        with indicator_col3:
            st.metric(
                "High-Amount Flags",
                f'{overview["high_amount_flag_count"]:,}'
            )

        st.divider()

        st.markdown("### Flagged Transaction Review")

        st.write(
            "These records are selected using transaction risk indicators. "
            "They are review candidates, not confirmed fraud decisions."
        )

        record_limit = st.slider(
            "Number of flagged transactions to display",
            min_value=5,
            max_value=100,
            value=20,
            step=5
        )

        flagged_df = fraud_service.get_flagged_transactions(
            limit=2000
        )

        if flagged_df is not None and not flagged_df.empty:

            st.metric(
                "Flagged Records Displayed",
                len(flagged_df)
            )

            available_indicators = [
                "velocity_flag_bool",
                "geo_anomaly_flag_bool",
                "high_amount_flag_bool"
            ]

            for column in available_indicators:
                if column not in flagged_df.columns:
                    flagged_df[column] = False

            filter_col1, filter_col2, filter_col3 = st.columns(3)

            with filter_col1:
                velocity_filter = st.checkbox(
                    "Velocity indicator",
                    value=False,
                    key="fraud_velocity_filter"
                )

            with filter_col2:
                geo_filter = st.checkbox(
                    "Geographical anomaly",
                    value=False,
                    key="fraud_geo_filter"
                )

            with filter_col3:
                amount_filter = st.checkbox(
                    "High amount",
                    value=False,
                    key="fraud_amount_filter"
                )

            filtered_df = flagged_df.copy()

            if velocity_filter:
                filtered_df = filtered_df[
                    filtered_df["velocity_flag_bool"] == True
                ]

            if geo_filter:
                filtered_df = filtered_df[
                    filtered_df["geo_anomaly_flag_bool"] == True
                ]

            if amount_filter:
                filtered_df = filtered_df[
                    filtered_df["high_amount_flag_bool"] == True
                ]
            filtered_df = filtered_df.sort_values(
                 by="indicator_count",
             ascending=True
            )
            
            st.write(
                f"Showing {len(filtered_df)} matching records "
                f"from {len(flagged_df)} retrieved records."
            )

            preferred_columns = [
                "transaction_id",
                "timestamp",
                "amount_inr",
                "merchant_name",
                "merchant_category",
                "transaction_type",
                "city",
                "velocity_flag_bool",
                "geo_anomaly_flag_bool",
                "high_amount_flag_bool",
                "indicator_count",
                "risk_indicator_status",
                "fraud_label",
                "fraud_reason"
            ]

            display_columns = [
                column for column in preferred_columns
                if column in filtered_df.columns
            ]

            display_df = filtered_df[display_columns].head(record_limit).copy()

            if "fraud_label" in display_df.columns:
                display_df["fraud_label"] = (
                    display_df["fraud_label"]
                    .map({0: "Historical Non-Fraud", 1: "Historical Fraud"})
                    .fillna(display_df["fraud_label"].astype(str))
                )

            st.metric(
                "Matching Flagged Records",
                len(filtered_df)
            )

            display_df = display_df.head(record_limit)

            st.write(
                f"Displaying {len(display_df)} records "
                f"out of {len(filtered_df)} matching records."
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

            st.markdown("### Indicator Summary")

            if "indicator_count" in filtered_df.columns:

                indicator_summary = (
                    filtered_df["indicator_count"]
                    .value_counts()
                    .sort_index()
                )

                st.bar_chart(indicator_summary)

        else:

            st.info("No flagged transaction records were returned.")

        st.warning(
            "This module uses historical labels and rule-based transaction "
            "indicators. It does not perform live fraud detection or "
            "independently confirm fraudulent transactions."
        )

    except Exception as error:

        st.error(
            f"Unable to load Fraud Intelligence: "
            f"{type(error).__name__}: {error}"
        )

elif page == "RAG Knowledge Base":

    from src import rag_service

    st.title("RAG Knowledge Base")

    st.markdown(
        "Explore banking policy documents and curated Q&A evidence "
        "using semantic retrieval."
    )

    st.info(
        "Retrieved passages are supporting information for human review. "
        "Q&A records are distinguished from official policy evidence."
    )

    st.markdown("### Knowledge Retrieval")

    with st.form("rag_retrieval_form"):

        query = st.text_area(
            "Enter your banking query",
            placeholder="Example: I see a transaction I did not make.",
            height=100
        )

        category_options = [
            "All Categories",
            "Fraud",
            "Account Access",
            "KYC",
            "Loan",
            "Merchant Dispute"
        ]

        selected_category = st.selectbox(
            "Banking category",
            category_options
        )

        top_k = st.slider(
            "Number of passages to retrieve",
            min_value=1,
            max_value=10,
            value=4
        )

        include_qa = st.checkbox(
            "Include Q&A knowledge-base evidence",
            value=True
        )

        submitted = st.form_submit_button(
            "Retrieve Knowledge",
            use_container_width=True
        )

    if submitted:

        if not query.strip():

            st.warning("Please enter a banking query.")

        else:

            try:

                category = (
                    None
                    if selected_category == "All Categories"
                    else selected_category
                )

                with st.spinner("Searching the banking knowledge base..."):

                    rag_result = (
                        rag_service.retrieve_with_automatic_routing(
                            query=query.strip(),
                            category=category,
                            top_k=top_k,
                            candidate_k=30,
                            include_qa=include_qa,
                            min_similarity=0.3,
                            fallback_threshold=0.25
                        )
                    )

                st.session_state["rag_dashboard_result"] = rag_result

                st.success("Knowledge retrieval completed.")

            except Exception as error:

                st.error(
                    f"RAG retrieval failed: "
                    f"{type(error).__name__}: {error}"
                )

    rag_result = st.session_state.get("rag_dashboard_result")

    if rag_result:

        st.divider()

        st.markdown("### Retrieval Summary")

        results = rag_result.get("results", [])

        policy_results = [
            item for item in results
            if item.get("source_type") == "policy"
        ]

        qa_results = [
            item for item in results
            if item.get("source_type") == "qa"
        ]

        metric_col1, metric_col2, metric_col3 = st.columns(3)

        with metric_col1:
            st.metric(
                "Total Passages",
                rag_result.get("result_count", len(results))
            )

        with metric_col2:
            st.metric(
                "Policy Evidence",
                len(policy_results)
            )

        with metric_col3:
            st.metric(
                "Q&A Evidence",
                len(qa_results)
            )

        st.markdown("### Retrieval Configuration")

        config_col1, config_col2, config_col3 = st.columns(3)

        with config_col1:
            st.write(
                "**Category:**",
                rag_result.get("requested_category") or "All Categories"
            )

        with config_col2:
            st.write(
                "**Embedding Model:**",
                rag_result.get("embedding_model", "Not available")
            )

        with config_col3:
            st.write(
                "**Routing Mode:**",
                rag_result.get("routing_mode", "Not available")
            )

        st.markdown("### Automatic Section Routing")

        routing_col1, routing_col2, routing_col3 = st.columns(3)

        with routing_col1:
            st.metric(
                "Automatic Routing",
                "Yes" if rag_result.get(
                    "automatic_routing_applied"
                ) else "No"
            )

        with routing_col2:
            st.metric(
                "Fallback Used",
                "Yes" if rag_result.get("fallback_used") else "No"
            )

        with routing_col3:
            st.metric(
                "Retrieved Passages",
                len(results)
            )

        recommended_sections = rag_result.get(
            "recommended_sections"
        ) or []

        if recommended_sections:
            st.write("**Recommended policy sections:**")
            for section in recommended_sections:
                st.write(f"- {section}")

        fallback_sections = rag_result.get("fallback_sections") or []

        if fallback_sections:
            st.write("**Fallback sections:**")
            for section in fallback_sections:
                st.write(f"- {section}")

        missing_sections = rag_result.get(
            "missing_sections_after_fallback"
        ) or []

        if missing_sections:
            st.warning(
                "Some recommended sections were not retrieved: "
                + ", ".join(missing_sections)
            )

        st.divider()

        st.markdown("### Policy Evidence")

        if policy_results:

            for index, item in enumerate(policy_results, start=1):

                similarity = item.get("similarity", 0)

                with st.expander(
                    f"Policy Passage {index} | "
                    f"Similarity: {similarity:.2%}"
                ):

                    st.write(
                        "**Source file:**",
                        item.get("source_file", "Unknown")
                    )

                    st.write(
                        "**Section:**",
                        item.get("section_title") or "Not specified"
                    )

                    st.write(
                        "**Category:**",
                        item.get("category", "Unknown")
                    )

                    st.write(
                        "**Content:**"
                    )

                    st.write(item.get("content", "No content available."))

        else:

            st.info(
                "No official policy passages were retrieved for this query."
            )

        st.divider()

        st.markdown("### Q&A Knowledge Evidence")

        if qa_results:

            for index, item in enumerate(qa_results, start=1):

                similarity = item.get("similarity", 0)

                with st.expander(
                    f"Q&A Passage {index} | "
                    f"Similarity: {similarity:.2%}"
                ):

                    st.write(
                        "**Source file:**",
                        item.get("source_file", "Unknown")
                    )

                    st.write(
                        "**Category:**",
                        item.get("category", "Unknown")
                    )

                    st.write(
                        "**Similarity:**",
                        f"{similarity:.2%}"
                    )

                    st.write(
                        "**Content:**"
                    )

                    st.write(item.get("content", "No content available."))

        else:

            st.info(
                "No Q&A passages were retrieved."
            )

        st.warning(
            "Retrieved evidence is intended to assist human agents. "
            "Q&A examples are not automatically equivalent to official "
            "bank policy. Verify applicable policy before taking action."
        )

elif page == "Response Review":

    from src import support_workflow

    st.title("Response Review")

    st.markdown(
        "Generate policy-grounded customer response drafts "
        "with urgency assessment and human-review safeguards."
    )

    st.warning(
        "Advisory mode only. This interface does not perform banking "
        "transactions, block accounts, issue refunds, or approve loans."
    )

    # Load policy-grounded response templates
    template_file = (
        PROJECT_ROOT
        / "reports"
        / "response_generation"
        / "policy_grounded_response_templates.json"
    )

    with open(template_file, "r", encoding="utf-8") as file:
        response_templates = json.load(file)

    st.markdown("### Customer Query")

    customer_query = st.text_area(
        "Enter the customer's query",
        placeholder="Example: I see a transaction I did not make.",
        height=120,
        key="response_review_query"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        risk_level = st.selectbox(
            "Customer risk level",
            ["Unknown", "Low", "Medium", "High"],
            index=0
        )

    with col2:
        top_k = st.slider(
            "Evidence passages",
            min_value=1,
            max_value=10,
            value=4
        )

    with col3:
        include_qa = st.checkbox(
            "Include Q&A examples",
            value=False
        )

    generate_response = st.button(
        "Generate Response Draft",
        type="primary",
        use_container_width=True
    )

    if generate_response:

        if not customer_query.strip():

            st.warning("Please enter a customer query.")

        else:

            try:

                with st.spinner(
                    "Classifying query and retrieving policy evidence..."
                ):

                    result = support_workflow.process_support_query(
                        query=customer_query.strip(),
                        risk_level=risk_level,
                        top_k=top_k,
                        candidate_k=30,
                        include_qa=include_qa
                    )

                st.session_state["response_review_result"] = result

            except Exception as error:

                st.error(
                    f"Response generation failed: {error}"
                )

    # Display generated result
    result = st.session_state.get("response_review_result")

    if result:

        st.divider()

        st.markdown("### 1. Support Classification")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Category",
                result.get("category", "Unknown")
            )

        with col2:
            st.metric(
                "Predicted Intent",
                result.get("predicted_intent", "Unknown")
            )

        with col3:
            st.metric(
                "Intent Confidence",
                f"{result.get('intent_confidence_percent', 0):.2f}%"
                if result.get("intent_confidence_percent") is not None
                else "N/A"
            )

        with col4:
            st.metric(
                "Urgency",
                result.get("urgency_level", "Normal")
            )

        st.markdown("### 2. Ticket Priority and Review Status")

        col1, col2, col3 = st.columns(3)

        with col1:
            priority = result.get("priority", {})
            st.write("**Ticket priority**")
            st.write(priority)

        with col2:
            st.write("**Recommended escalation**")
            st.write(
                "Yes"
                if result.get("recommended_escalation")
                else "No"
            )

        with col3:
            st.write("**Human review required**")

            if result.get("human_review_required"):
                st.error("Yes - Review required")
            else:
                st.success("No review flag raised")

        review_reasons = result.get("review_reasons", [])

        if review_reasons:

            st.markdown("**Review reasons:**")

            for reason in review_reasons:
                st.warning(reason)

        st.markdown("### 3. Policy-Grounded Response Draft")

        category = result.get("category", "Account Access")

        template = response_templates.get(category)

        # Build an evidence-aware response for the current query.
        display_draft = result.get("response_draft", "")

        current_query = result.get("query", "").casefold()
        current_category = result.get("category", "")

        current_evidence = result.get("evidence", [])

        upi_policy_found = any(
            "upi failed transactions" in
            str(item.get("content", "")).casefold()
            and "t+1 business day" in
            str(item.get("content", "")).casefold()
            for item in current_evidence
            if item.get("source_type") == "policy"
        )

        is_upi_dispute = (
            current_category == "Merchant Dispute"
            and "upi" in current_query
            and upi_policy_found
        )

        if is_upi_dispute:
            display_draft += (
                "\n\nAccording to the retrieved policy, failed UPI "
                "transactions should be automatically reversed within "
                "T+1 business day. If the amount has not been reversed "
                "after this period, please contact the bank through its "
                "verified support channel for assistance. The applicable "
                "transaction details and status must be verified by a "
                "bank representative."
            )

        # Add personal-loan guidance only when matching policy evidence exists.
        personal_loan_policy_found = any(
            item.get("source_type") == "policy"
            and "personal loan (standard)" in str(
                item.get("content", "")
            ).casefold()
            and "3-5 working days" in str(
                item.get("content", "")
            ).casefold()
            for item in current_evidence
        )

        is_personal_loan = (
            current_category == "Loan"
            and "personal loan" in current_query
            and personal_loan_policy_found
        )

        if is_personal_loan:
            display_draft += (
                "\n\nAccording to the retrieved loan processing policy, "
                "the standard personal-loan processing timeline is "
                "3–5 working days. This timeline is subject to the "
                "bank's applicable processing and verification requirements. "
                "Please contact the branch or verified bank support channel "
                "to confirm your application's current status. This timeline "
                "does not confirm approval or disbursement."
            )

        st.text_area(
            "Suggested customer response",
            value=display_draft,
            height=300,
            key=(
                "response_review_safe_draft_display_"
                + str(abs(hash((
                    result.get("query", ""),
                    result.get("risk_level_input", "Unknown")
                ))))
            )
        )

        policy_count = result.get("policy_evidence_count", 0)
        qa_count = result.get("qa_evidence_count", 0)

        if policy_count > 0 and qa_count > 0:
            evidence_caption = (
                "This draft uses the current workflow with retrieved policy "
                "passages and Q&A examples. Customer-specific details require verification."
            )
        elif policy_count > 0:
            evidence_caption = (
                "This draft uses the current workflow and retrieved policy "
                "passages. Customer-specific details require verification."
            )
        elif qa_count > 0:
            evidence_caption = (
                "This draft uses the current workflow and retrieved Q&A "
                "examples. Official policy and customer-specific details require verification."
            )
        else:
            evidence_caption = (
                "No relevant policy passages or Q&A examples were retrieved. "
                "An authorized representative must verify guidance before responding."
            )

        st.caption(evidence_caption)

        # Keep unrelated saved templates out of UPI-specific responses.
        if not (is_upi_dispute or is_personal_loan):

            with st.expander(
                "View saved policy template (internal reference)"
            ):

                if template:
                    st.warning(
                        "Internal reference only. Verify illustrative "
                        "amounts and policy applicability before use."
                    )

                    st.text(template)

                else:
                    st.info(
                        "No saved template is available for this category."
                    )

        elif is_upi_dispute:

            st.info(
                "The saved card-dispute template is hidden because this "
                "query concerns UPI. The displayed guidance uses the "
                "retrieved UPI auto-reversal policy evidence."
            )

        else:

            st.info(
                "The saved loan template is hidden because this query "
                "concerns a personal loan. The displayed timeline uses "
                "the matching retrieved personal-loan policy evidence."
            )

        st.markdown("### 4. Retrieved Knowledge-Base Evidence")

        evidence = result.get("evidence", [])

        if evidence:

            st.write(
                f"Policy passages: {result.get('policy_evidence_count', 0)}"
            )

            st.write(
                f"Q&A examples: {result.get('qa_evidence_count', 0)}"
            )

            for index, item in enumerate(evidence, start=1):

                metadata = item.get("metadata") or {}

                source_type = (
                    item.get("source_type")
                    or metadata.get("source_type")
                    or "Unknown"
                )

                section = (
                    item.get("section_title")
                    or metadata.get("section_title")
                )

                if not section:
                    category_label = (
                        item.get("category")
                        or metadata.get("category")
                        or "General"
                    )
                    if source_type == "qa":
                        section = f"Q&A Example — {category_label}"
                    elif source_type == "policy":
                        section = f"Policy Passage — {category_label}"
                    else:
                        section = f"Retrieved Evidence — {category_label}"

                similarity = item.get("similarity", 0)

                with st.expander(
                    f"{index}. {section} ({source_type})"
                ):

                    st.write(
                        f"**Source:** {item.get('source_file', 'Unknown')}"
                    )

                    st.write(
                        f"**Similarity:** {similarity:.2%}"
                        if isinstance(similarity, (int, float))
                        else "Similarity unavailable"
                    )

                    st.write(item.get("content", ""))

        else:

            st.warning(
                "No knowledge-base evidence was retrieved. "
                "Human verification is necessary."
            )

        st.markdown("### 5. Retrieval and Routing Information")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.write("**Routing mode**")
            st.write(result.get("routing_mode", "Unknown"))

        with col2:
            st.write("**Fallback used**")
            st.write(result.get("fallback_used", False))

        with col3:
            st.write("**Policy evidence**")
            st.write(result.get("policy_evidence_count", 0))

        st.markdown("### 6. Advisory and Safety Information")

        st.info(
            "Suggested draft only. No account action, transaction block, "
            "refund, dispute filing, password reset, or loan approval "
            "has been performed."
        )

        st.caption(
            "A human banking representative must verify customer details, "
            "policy applicability and any required action."
        )


elif page == "Model Evaluation":
    st.title("Model & System Evaluation")
    st.markdown(
        "Evaluation summary of intent classification, "
        "knowledge retrieval, fraud intelligence and support workflow."
    )

    st.subheader("1. Intent Classification")

    col1, col2 = st.columns(2)
    col1.metric("Group CV Accuracy", "67.5%")
    col2.metric("Macro F1-Score", "0.671")

    st.caption(
        "Evaluation: Group cross-validation. "
        "These values are not training-set accuracy."
    )

    st.divider()

    st.subheader("2. RAG Evaluation")

    col1, col2 = st.columns(2)
    col1.metric("Successful Test Scenarios", "5 / 5")
    col2.metric("Top-5 Policy Coverage", "100%")

    st.caption(
        "Results from the five controlled retrieval evaluation scenarios. "
        "These results do not represent universal retrieval accuracy."
    )

    st.divider()

    st.subheader("3. Fraud Intelligence")

    col1, col2 = st.columns(2)
    col1.metric("Total Transactions", "2,000")
    col2.metric("Fraud-Labeled Transactions", "244")

    st.caption(
        "Fraud intelligence uses transaction indicators and rule-based flags. "
        "It is not a trained fraud prediction model."
    )

    st.divider()

    st.subheader("4. Urgency Classification")

    col1, col2, col3 = st.columns(3)
    col1.metric("Normal", "145")
    col2.metric("High", "20")
    col3.metric("Critical", "35")

    st.caption("Based on the 200 processed support tickets.")

    st.divider()

    st.subheader("5. Escalation & Human Review")

    col1, col2 = st.columns(2)
    col1.metric("Recommended Escalations", "50")
    col2.metric("Human Review Required", "25")

    st.caption(
        "Escalation and human-review figures are based on the "
        "integrated support intelligence evaluation."
    )

    st.success(
        "Evaluation summary loaded. This dashboard operates in "
        "advisory mode and does not perform banking transactions."
    )

