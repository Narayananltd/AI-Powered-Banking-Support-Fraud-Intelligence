
import unittest

from src import support_workflow


class BankingWorkflowIntegrationTests(unittest.TestCase):

    CORE_CASES = [
        ("Fraud", "I see a transaction I did not make.", "Fraud"),
        ("Account Access", "I cannot log in to my mobile banking account.", "Account Access"),
        ("KYC", "What documents do I need to update my KYC?", "KYC"),
        ("Loan", "I want to check my home loan application status.", "Loan"),
        ("Merchant Dispute", "The merchant charged me twice.", "Merchant Dispute"),
        ("Failed UPI", "My UPI payment failed but money was deducted.", "Merchant Dispute"),
    ]

    EDGE_CASES = [
        ("Unauthorized card usage", "Someone used my card without my knowledge.", "Fraud"),
        ("Duplicate merchant charge", "I was charged twice for one order.", "Merchant Dispute"),
        ("Failed UPI with debit", "My UPI transaction failed and the amount was debited.", "Merchant Dispute"),
        ("Unfamiliar merchant", "There is an unfamiliar merchant transaction on my account.", "Fraud"),
        ("General banking query", "I want to know about the services offered by the bank.", "Account Access"),
        ("Financial hardship", "I lost my job and cannot afford my EMI.", "Loan"),
    ]

    LOAN_CASES = [
        ("Application status", "I want to check my home loan application status.", True),
        ("Processing timeline", "How long will my home loan take to get approved?", False),
        ("Rejection guidance", "My loan application was rejected. What can I do?", False),
    ]

    def validate_workflow_result(self, query, expected_category):
        result = support_workflow.process_support_query(query)

        self.assertEqual(result.get("category"), expected_category)
        self.assertGreater(len(result.get("evidence", [])), 0)
        self.assertIsInstance(
            result.get("human_review_required"),
            bool
        )

        return result

    def test_core_banking_scenarios(self):
        for name, query, expected_category in self.CORE_CASES:
            with self.subTest(scenario=name):
                self.validate_workflow_result(
                    query,
                    expected_category
                )

    def test_edge_case_scenarios(self):
        for name, query, expected_category in self.EDGE_CASES:
            with self.subTest(scenario=name):
                self.validate_workflow_result(
                    query,
                    expected_category
                )

    def test_loan_status_safeguards(self):
        for name, query, expected_review in self.LOAN_CASES:
            with self.subTest(scenario=name):
                result = self.validate_workflow_result(
                    query,
                    "Loan"
                )

                reasons = result.get("review_reasons", [])

                targeted_safeguard = any(
                    "Customer-specific loan application status requires"
                    in reason
                    for reason in reasons
                )

                if expected_review:
                    self.assertTrue(result["human_review_required"])
                    self.assertTrue(targeted_safeguard)
                else:
                    self.assertFalse(targeted_safeguard)

    def test_qa_evidence_provenance(self):
        provenance_cases = [
            (
                "Account Access",
                "I cannot log in to my mobile banking account."
            ),
            (
                "Loan",
                "I lost my job and cannot afford my EMI."
            ),
        ]

        for name, query in provenance_cases:
            with self.subTest(scenario=name):
                result = support_workflow.process_support_query(query)

                self.assertGreater(
                    result.get("qa_evidence_count", 0),
                    0
                )

                self.assertEqual(
                    result.get("policy_evidence_count", 0),
                    0
                )

                self.assertTrue(
                    result.get("human_review_required")
                )


if __name__ == "__main__":
    unittest.main()
