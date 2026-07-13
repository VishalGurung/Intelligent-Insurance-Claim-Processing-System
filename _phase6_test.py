# ---------------------------------------------------------------------------
# Phase 6: Quick Verification Script
# ---------------------------------------------------------------------------
# Run with: python _phase6_test.py
#
# This script submits three representative claims through the workflow and
# verifies that the routing, human review node, and apply_human_review helper
# behave as expected.
# ---------------------------------------------------------------------------

from state import create_claim_state
from workflow import apply_human_review, claim_graph


def run_test(name, claim_state, expected_path, expected_final, apply_review=None):
    print(f"\n=== {name} ===")
    result = claim_graph.invoke(claim_state)

    print("Execution path:", " -> ".join(result.get("execution_path") or []))
    print("Final decision:", result.get("final_decision"))
    print("Recommendation:", result.get("recommendation"))
    print("Recommendation reason:", result.get("recommendation_reason"))

    # Verify the path ends as expected.
    actual_path = result.get("execution_path") or []
    assert actual_path[-1] == expected_path, f"Expected {expected_path}, got {actual_path[-1]}"
    assert result.get("final_decision") == expected_final, f"Expected {expected_final}, got {result.get('final_decision')}"

    # If a review action is supplied, apply it and verify the update.
    if apply_review:
        decision, comments = apply_review
        apply_human_review(result, decision, comments)
        print("After human review:")
        print("Reviewer decision:", result.get("reviewer_decision"))
        print("Reviewer comments:", result.get("reviewer_comments"))
        print("Updated final decision:", result.get("final_decision"))

    print("PASS")


# Test 1: Low-risk claim with complete documents -> APPROVED
approved_state = create_claim_state(
    claim_id="CLM-001",
    customer_name="Alice",
    policy_number="POL-ACTIVE-12345",
    claim_type="Travel",
    claim_amount=5000.0,
    incident_date="2026-07-01",
    description="Lost luggage during trip",
    documents_uploaded=["incident report.pdf", "receipt.pdf"],
)
run_test("Approved claim", approved_state, "approved_node", "APPROVED")

# Test 2: Ineligible policy -> REJECTED
rejected_state = create_claim_state(
    claim_id="CLM-002",
    customer_name="Bob",
    policy_number="POL-INACTIVE-99999",
    claim_type="Motor",
    claim_amount=20000.0,
    incident_date="2026-07-05",
    description="Car accident damage",
    documents_uploaded=["police fir.pdf", "repair estimate.pdf", "photo.jpg"],
)
run_test("Rejected claim", rejected_state, "rejected_node", "REJECTED")

# Test 3: Missing documents -> HUMAN REVIEW -> reviewer approves
manual_state = create_claim_state(
    claim_id="CLM-003",
    customer_name="Carol",
    policy_number="POL-ACTIVE-12345",
    claim_type="Health",
    claim_amount=15000.0,
    incident_date="2026-07-10",
    description="Hospitalization",
    documents_uploaded=["hospital report.pdf"],  # missing medical bill
)
run_test(
    "Manual review claim",
    manual_state,
    "human_review_node",
    "MANUAL_REVIEW",
    apply_review=("APPROVED", "Documents look acceptable after phone verification."),
)

print("\n=== All Phase 6 tests passed ===")
