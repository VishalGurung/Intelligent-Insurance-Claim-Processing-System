# ---------------------------------------------------------------------------
# Phase 6: Page 3 - Manual Review Queue
# ---------------------------------------------------------------------------
# This page lists all claims that were routed to the Human Review Node
# (final_decision == MANUAL_REVIEW). Reviewers can inspect claim details,
# risk score, fraud indicators, missing documents, and AI recommendation,
# then choose to Approve, Reject, or Request Additional Documents.
# ---------------------------------------------------------------------------

import streamlit as st

from history import add_or_update_claim, get_history, initialize_history
from workflow import apply_human_review

initialize_history()

st.set_page_config(
    page_title="Manual Review Queue",
    page_icon="📝",
    layout="centered",
)

st.title("Manual Review Queue")

# A claim is in the manual review queue if its final_decision is MANUAL_REVIEW.
queue = [
    claim
    for claim in get_history()
    if claim.get("final_decision") == "MANUAL_REVIEW"
]

if not queue:
    st.info("No claims are currently in the manual review queue.")
else:
    st.write(f"**{len(queue)}** claim(s) require manual review.")

    for claim in queue:
        with st.expander(
            f"Claim {claim['claim_id']} - {claim['customer_name']} ({claim['claim_type']})"
        ):
            st.subheader("Claim Details")
            st.write(f"**Claim ID:** {claim['claim_id']}")
            st.write(f"**Customer Name:** {claim['customer_name']}")
            st.write(f"**Policy Number:** {claim['policy_number']}")
            st.write(f"**Claim Type:** {claim['claim_type']}")
            st.write(f"**Claim Amount:** {claim['claim_amount']:,.2f}")
            st.write(f"**Incident Date:** {claim['incident_date']}")
            st.write(f"**Description:** {claim['description']}")

            st.subheader("AI Assessment")
            st.write(f"**Risk Score:** {claim.get('risk_score')}")
            st.write(f"**Risk Level:** {claim.get('risk_level')}")
            st.write(f"**Fraud Score:** {claim.get('fraud_score')}")
            st.write(f"**Fraud Indicators:** {claim.get('fraud_indicators')}")
            st.write(f"**Missing Documents:** {claim.get('missing_documents')}")
            st.write(f"**AI Recommendation:** {claim.get('recommendation')}")
            st.write(f"**Recommendation Reason:** {claim.get('recommendation_reason')}")

            # Show any reviewer comments already recorded.
            if claim.get("reviewer_comments"):
                st.subheader("Previous Reviewer Comments")
                st.write(claim.get("reviewer_comments"))

            st.subheader("Reviewer Actions")

            # Use a unique form key per claim so multiple review forms can
            # exist on the same page without conflicting.
            form_key = f"review_form_{claim['claim_id']}"
            with st.form(form_key):
                reviewer_action = st.radio(
                    "Reviewer Action",
                    options=["Approve", "Reject", "Request Additional Documents"],
                    key=f"action_{claim['claim_id']}",
                )
                reviewer_comments = st.text_area(
                    "Reviewer Comments",
                    key=f"comments_{claim['claim_id']}",
                )
                review_submitted = st.form_submit_button("Submit Review")

            if review_submitted:
                action_map = {
                    "Approve": "APPROVED",
                    "Reject": "REJECTED",
                    "Request Additional Documents": "REQUEST_ADDITIONAL_DOCUMENTS",
                }
                reviewer_decision = action_map[reviewer_action]

                # Apply the reviewer decision in place and update history.
                apply_human_review(claim, reviewer_decision, reviewer_comments)
                add_or_update_claim(claim)

                if reviewer_decision == "APPROVED":
                    st.success(
                        f"Claim **{claim['claim_id']}** approved by reviewer."
                    )
                elif reviewer_decision == "REJECTED":
                    st.error(
                        f"Claim **{claim['claim_id']}** rejected by reviewer."
                    )
                else:
                    st.info(
                        f"Additional documents requested for claim **{claim['claim_id']}**."
                    )
