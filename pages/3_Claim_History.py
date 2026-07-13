# ---------------------------------------------------------------------------
# Phase 6: Page 4 - Claim History / Audit Trail
# ---------------------------------------------------------------------------
# This page displays the complete audit trail for all processed claims.
# It includes the claim ID, customer name, graph path followed, node
# outputs, AI recommendation, reviewer decision, final status, and timestamp.
# ---------------------------------------------------------------------------

import streamlit as st

from history import get_history, initialize_history

initialize_history()

st.set_page_config(
    page_title="Claim History",
    page_icon="📜",
    layout="centered",
)

st.title("Claim History / Audit Trail")

history = get_history()

if not history:
    st.info("No claims have been processed yet. Submit a claim from the Claim Submission page.")
else:
    st.write(f"**{len(history)}** claim(s) in history.")

    for claim in history:
        final_decision = claim.get("final_decision", "PENDING")

        if final_decision == "APPROVED":
            status_icon = "🟢"
        elif final_decision == "REJECTED":
            status_icon = "🔴"
        else:
            status_icon = "🟡"

        with st.expander(
            f"{status_icon} {claim['claim_id']} - {claim['customer_name']} "
            f"[{final_decision}] @ {claim.get('timestamp', 'N/A')}"
        ):
            st.write(f"**Claim ID:** {claim['claim_id']}")
            st.write(f"**Customer Name:** {claim['customer_name']}")
            st.write(f"**Policy Number:** {claim['policy_number']}")
            st.write(f"**Claim Type:** {claim['claim_type']}")
            st.write(f"**Claim Amount:** {claim['claim_amount']:,.2f}")
            st.write(f"**Incident Date:** {claim['incident_date']}")
            st.write(f"**Description:** {claim['description']}")

            st.write("**Graph Path Followed:**")
            execution_path = claim.get("execution_path") or []
            if execution_path:
                st.write(" -> ".join(execution_path))
            else:
                st.write("No path recorded.")

            st.write("**Node Outputs:**")
            node_outputs = {
                "Validation Status": claim.get("validation_status"),
                "Validation Reason": claim.get("validation_reason"),
                "Policy Status": claim.get("policy_status"),
                "Policy Eligible": claim.get("policy_eligible"),
                "Coverage Amount": claim.get("coverage_amount"),
                "Document Status": claim.get("document_status"),
                "Missing Documents": claim.get("missing_documents"),
                "Fraud Score": claim.get("fraud_score"),
                "Fraud Indicators": claim.get("fraud_indicators"),
                "Risk Score": claim.get("risk_score"),
                "Risk Level": claim.get("risk_level"),
            }
            for key, value in node_outputs.items():
                st.write(f"- {key}: {value}")

            st.write(f"**AI Recommendation:** {claim.get('recommendation')}")
            st.write(f"**Recommendation Reason:** {claim.get('recommendation_reason')}")

            reviewer_decision = claim.get("reviewer_decision")
            if reviewer_decision and reviewer_decision != "PENDING":
                st.write(f"**Reviewer Decision:** {reviewer_decision}")
                st.write(f"**Reviewer Comments:** {claim.get('reviewer_comments')}")
            else:
                st.write("**Reviewer Decision:** Not reviewed")

            st.write(f"**Final Decision:** {final_decision}")
            st.write(f"**Timestamp:** {claim.get('timestamp', 'N/A')}")

            st.markdown("**Audit Log:**")
            for entry in claim.get("audit_log") or []:
                st.write(f"- {entry}")
