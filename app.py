import datetime

import streamlit as st

from history import add_or_update_claim, initialize_history
from state import ClaimState, create_claim_state
from workflow import apply_human_review, claim_graph

# ---------------------------------------------------------------------------
# Phase 6: Intelligent Insurance Claim Processing System
# ---------------------------------------------------------------------------
# This Streamlit application provides a claim submission portal with a
# complete LangGraph multi-agent workflow and human-in-the-loop review.
#
# Workflow:
#   Claim Submission -> Validation -> Policy -> Documents -> Fraud -> Risk ->
#   Recommendation -> Conditional Router -> (APPROVED / REJECTED / HUMAN REVIEW)
#
# The Human Review Node is the terminal node for claims routed to MANUAL_REVIEW.
# Reviewers can approve, reject, or request additional documents. Their
# decision and comments are captured in the shared state and saved to an
# in-memory history in Streamlit session state.
#
# Additional pages:
#   - Agent Dashboard (node outputs and graph progression)
#   - Manual Review Queue (review claims routed to human review)
#   - Claim History / Audit Trail (processed claims with timestamps)
# ---------------------------------------------------------------------------

# Initialize the shared claim history. Safe to call on every rerun.
initialize_history()

# Page configuration: sets the browser tab title and layout.
st.set_page_config(
    page_title="Insurance Claim Submission",
    page_icon="🛡️",
    layout="centered",
)

# Title shown at the top of the page.
st.title("Insurance Claim Submission")

st.markdown(
    "Fill in the details below to submit a new insurance claim. "
    "Required fields are marked with an asterisk (*)."
)

# ---------------------------------------------------------------------------
# Claim Submission Form
# ---------------------------------------------------------------------------
# st.form groups related input widgets together. The form is submitted only
# when the user clicks the Submit button.
# ---------------------------------------------------------------------------
with st.form("claim_submission_form"):
    # Customer and policy identification
    customer_name = st.text_input("Customer Name *")
    policy_number = st.text_input("Policy Number *")
    claim_id = st.text_input("Claim ID *")

    # Claim details
    # Dropdown for claim type to keep the input controlled, like an enum.
    claim_type = st.selectbox(
        "Claim Type *",
        options=[
            "",
            "Motor",
            "Health",
            "Home",
            "Travel",
            "Life",
        ],
        index=0,
    )

    claim_amount = st.number_input(
        "Claim Amount *",
        min_value=0.0,
        step=100.0,
        format="%.2f",
    )

    # Incident date picker.
    # Default to today for convenience.
    incident_date = st.date_input(
        "Incident Date *",
        value=datetime.date.today(),
    )

    incident_description = st.text_area("Incident Description *")

    # Document upload control.
    # accept allows common document types. multiple=True lets the user upload
    # more than one file at once.
    uploaded_documents = st.file_uploader(
        "Upload Supporting Documents",
        type=["pdf", "png", "jpg", "jpeg", "doc", "docx"],
        accept_multiple_files=True,
    )

    # Submit button for the form.
    submitted = st.form_submit_button("Submit Claim")

# ---------------------------------------------------------------------------
# Validation and Display
# ---------------------------------------------------------------------------
# When the form is submitted, validate the inputs, run the LangGraph workflow,
# and display the results. If the claim is routed to MANUAL_REVIEW, show the
# human review form so a reviewer can make the final decision.
# ---------------------------------------------------------------------------
if submitted:
    errors = []

    # Basic validation rules.
    if not customer_name or not customer_name.strip():
        errors.append("Customer Name is required.")

    if not policy_number or not policy_number.strip():
        errors.append("Policy Number is required.")

    if not claim_id or not claim_id.strip():
        errors.append("Claim ID is required.")

    if not claim_type:
        errors.append("Please select a Claim Type.")

    if claim_amount <= 0:
        errors.append("Claim Amount must be greater than 0.")

    if incident_date > datetime.date.today():
        errors.append("Incident Date cannot be in the future.")

    if not incident_description or not incident_description.strip():
        errors.append("Incident Description is required.")

    # Show errors if validation failed.
    if errors:
        st.error("Please fix the following errors before submitting:")
        for error in errors:
            st.write(f"- {error}")
    else:
        # Validation passed: display the submitted claim values.
        st.success("Claim submitted successfully!")

        st.subheader("Submitted Claim Details")

        submitted_data = {
            "Customer Name": customer_name.strip(),
            "Policy Number": policy_number.strip(),
            "Claim ID": claim_id.strip(),
            "Claim Type": claim_type,
            "Claim Amount": f"{claim_amount:,.2f}",
            "Incident Date": incident_date.strftime("%Y-%m-%d"),
            "Incident Description": incident_description.strip(),
            "Number of Documents Uploaded": len(uploaded_documents),
        }

        # Display each field in a clean key-value format.
        for key, value in submitted_data.items():
            st.write(f"**{key}:** {value}")

        # If documents were uploaded, list their names.
        if uploaded_documents:
            st.markdown("**Uploaded Documents:**")
            for doc in uploaded_documents:
                st.write(f"- {doc.name} ({doc.type}, {doc.size} bytes)")

        # Build the shared claim state from the submitted values.
        # This is the object that LangGraph will pass through its agent nodes.
        claim_state: ClaimState = create_claim_state(
            claim_id=claim_id.strip(),
            customer_name=customer_name.strip(),
            policy_number=policy_number.strip(),
            claim_type=claim_type,
            claim_amount=claim_amount,
            incident_date=incident_date.strftime("%Y-%m-%d"),
            description=incident_description.strip(),
            documents_uploaded=[doc.name for doc in uploaded_documents],
        )

        # Execute the compiled LangGraph workflow.
        # The graph starts at the Validation Node and ends at a terminal node.
        updated_state = claim_graph.invoke(claim_state)

        # Save the result to the shared in-memory history.
        add_or_update_claim(updated_state)

        # Keep the latest processed claim in session state for the review form.
        st.session_state["last_processed_claim"] = updated_state

        # Display the updated state returned by the graph.
        # The expander keeps the page clean until the user wants to inspect it.
        with st.expander("Debug: Updated Claim State"):
            st.json(updated_state)

        # Display the output produced by each node in a readable format.
        # This breaks down the final state by node responsibility.
        st.subheader("Processing Results by Node")

        node_outputs = {
            "Claim Validation": {
                "Status": updated_state.get("validation_status"),
                "Reason": updated_state.get("validation_reason"),
            },
            "Policy Verification": {
                "Policy Status": updated_state.get("policy_status"),
                "Policy Eligible": updated_state.get("policy_eligible"),
                "Coverage Amount": updated_state.get("coverage_amount"),
            },
            "Document Verification": {
                "Document Status": updated_state.get("document_status"),
                "Missing Documents": updated_state.get("missing_documents"),
            },
            "Fraud Detection": {
                "Fraud Score": updated_state.get("fraud_score"),
                "Fraud Indicators": updated_state.get("fraud_indicators"),
            },
            "Risk Assessment": {
                "Risk Score": updated_state.get("risk_score"),
                "Risk Level": updated_state.get("risk_level"),
            },
            "Recommendation": {
                "Recommendation": updated_state.get("recommendation"),
                "Reason": updated_state.get("recommendation_reason"),
            },
        }

        for node_name, outputs in node_outputs.items():
            with st.expander(node_name):
                for key, value in outputs.items():
                    st.write(f"**{key}:** {value}")

        # Display the final decision produced by the conditional router.
        # final_decision directly tells us which terminal path the workflow
        # followed: APPROVED, REJECTED, or MANUAL_REVIEW.
        st.subheader("Final Decision and Workflow Path")

        final_decision = updated_state.get("final_decision", "PENDING")
        audit_log = updated_state.get("audit_log") or []
        execution_path = updated_state.get("execution_path") or []

        st.write(f"**Final Decision:** {final_decision}")
        st.write(f"**Workflow Path:** {' -> '.join(execution_path)}")

        if audit_log:
            st.markdown("**Audit Log:**")
            for entry in audit_log:
                st.write(f"- {entry}")

# ---------------------------------------------------------------------------
# Human Review Section
# ---------------------------------------------------------------------------
# If the most recently processed claim was routed to MANUAL_REVIEW and a
# reviewer decision has not yet been recorded, display the human review form.
# This form is outside the claim submission form so it can be submitted
# independently after the graph has finished executing.
# ---------------------------------------------------------------------------
last_claim = st.session_state.get("last_processed_claim")
if (
    last_claim
    and last_claim.get("final_decision") == "MANUAL_REVIEW"
    and last_claim.get("reviewer_decision") == "PENDING"
):
    st.subheader("Human Review Required")
    st.warning(
        f"Claim ID **{last_claim['claim_id']}** has been routed to manual review. "
        "Please select a reviewer action and add comments."
    )

    with st.form("human_review_form"):
        reviewer_action = st.radio(
            "Reviewer Action",
            options=["Approve", "Reject", "Request Additional Documents"],
            help="Choose the final reviewer decision for this claim.",
        )

        reviewer_comments = st.text_area(
            "Reviewer Comments",
            placeholder="Enter your comments here...",
        )

        review_submitted = st.form_submit_button("Submit Review")

    if review_submitted:
        # Map the friendly UI action to the values used by apply_human_review.
        action_map = {
            "Approve": "APPROVED",
            "Reject": "REJECTED",
            "Request Additional Documents": "REQUEST_ADDITIONAL_DOCUMENTS",
        }
        reviewer_decision = action_map[reviewer_action]

        # Apply the reviewer's decision to the shared state.
        apply_human_review(last_claim, reviewer_decision, reviewer_comments)

        # Save the updated state to history and back to session state.
        add_or_update_claim(last_claim)
        st.session_state["last_processed_claim"] = last_claim

        # Provide feedback based on the reviewer decision.
        if reviewer_decision == "APPROVED":
            st.success(
                f"Claim **{last_claim['claim_id']}** has been approved by the reviewer."
            )
        elif reviewer_decision == "REJECTED":
            st.error(
                f"Claim **{last_claim['claim_id']}** has been rejected by the reviewer."
            )
        else:
            st.info(
                f"Additional documents requested for claim **{last_claim['claim_id']}**."
            )

        st.write(f"**Updated Final Decision:** {last_claim['final_decision']}")
        st.write(f"**Reviewer Comments:** {last_claim['reviewer_comments']}")

        st.markdown("**Updated Audit Log:**")
        for entry in last_claim.get("audit_log", []):
            st.write(f"- {entry}")
