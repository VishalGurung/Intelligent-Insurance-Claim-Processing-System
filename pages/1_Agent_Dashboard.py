# ---------------------------------------------------------------------------
# Phase 6: Page 2 - LangGraph Agent Dashboard
# ---------------------------------------------------------------------------
# This page displays the outputs from each LangGraph node and shows the
# graph progression for a selected processed claim. It is useful for
# explainability and debugging.
# ---------------------------------------------------------------------------

import streamlit as st

from history import get_history, initialize_history

initialize_history()

st.set_page_config(
    page_title="Agent Dashboard",
    page_icon="🤖",
    layout="centered",
)

st.title("LangGraph Agent Dashboard")

history = get_history()

if not history:
    st.info("No claims have been processed yet. Submit a claim from the Claim Submission page.")
else:
    # Let the user pick a claim to inspect. Most recent claims appear first.
    claim_options = {
        f"{claim['claim_id']} - {claim['customer_name']} ({claim.get('final_decision', 'PENDING')})": claim
        for claim in reversed(history)
    }
    selected_key = st.selectbox("Select a claim", list(claim_options.keys()))
    selected_claim = claim_options[selected_key]

    st.subheader("Graph Progression")

    execution_path = selected_claim.get("execution_path") or []

    # Show each step in the path with a status badge-like message.
    if execution_path:
        step_labels = []
        for step in execution_path:
            if step == "approved_node":
                label = f"🟢 {step}"
            elif step == "rejected_node":
                label = f"🔴 {step}"
            elif step == "human_review_node":
                label = f"🟡 {step}"
            else:
                label = f"🔵 {step}"
            step_labels.append(label)

        st.write(" -> ".join(step_labels))
    else:
        st.write("No execution path recorded.")

    st.subheader("Node Outputs")

    # Display each node's outputs in the order they execute in the graph.
    with st.expander("Claim Validation", expanded=True):
        st.write(f"**Status:** {selected_claim.get('validation_status')}")
        st.write(f"**Reason:** {selected_claim.get('validation_reason')}")

    with st.expander("Policy Verification", expanded=True):
        st.write(f"**Policy Status:** {selected_claim.get('policy_status')}")
        st.write(f"**Policy Eligible:** {selected_claim.get('policy_eligible')}")
        st.write(f"**Coverage Amount:** {selected_claim.get('coverage_amount')}")

    with st.expander("Document Verification", expanded=True):
        st.write(f"**Document Status:** {selected_claim.get('document_status')}")
        st.write(f"**Missing Documents:** {selected_claim.get('missing_documents')}")

    with st.expander("Fraud Detection", expanded=True):
        st.write(f"**Fraud Score:** {selected_claim.get('fraud_score')}")
        st.write(f"**Fraud Indicators:** {selected_claim.get('fraud_indicators')}")

    with st.expander("Risk Assessment", expanded=True):
        st.write(f"**Risk Score:** {selected_claim.get('risk_score')}")
        st.write(f"**Risk Level:** {selected_claim.get('risk_level')}")

    with st.expander("Recommendation", expanded=True):
        st.write(f"**Recommendation:** {selected_claim.get('recommendation')}")
        st.write(f"**Reason:** {selected_claim.get('recommendation_reason')}")

    st.subheader("Final Recommendation and Explanation")

    final_decision = selected_claim.get("final_decision", "PENDING")

    if final_decision == "APPROVED":
        st.success(f"**Final Decision:** {final_decision}")
    elif final_decision == "REJECTED":
        st.error(f"**Final Decision:** {final_decision}")
    elif final_decision == "MANUAL_REVIEW":
        st.warning(f"**Final Decision:** {final_decision}")
    else:
        st.info(f"**Final Decision:** {final_decision}")

    st.write(f"**AI Recommendation:** {selected_claim.get('recommendation')}")
    st.write(f"**Recommendation Reason:** {selected_claim.get('recommendation_reason')}")

    if selected_claim.get("reviewer_decision") and selected_claim.get("reviewer_decision") != "PENDING":
        st.write(f"**Reviewer Decision:** {selected_claim.get('reviewer_decision')}")
        st.write(f"**Reviewer Comments:** {selected_claim.get('reviewer_comments')}")
