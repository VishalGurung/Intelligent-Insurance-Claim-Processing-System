import datetime
import re

from langgraph.graph import END, StateGraph

from state import ClaimState


# ---------------------------------------------------------------------------
# Phase 6: Human Review Node and Final Workflow
# ---------------------------------------------------------------------------
# This module builds the complete workflow required by the case study:
#
#   START -> Validation -> Policy -> Documents -> Fraud -> Risk ->
#   Recommendation -> Conditional Router -> (APPROVED / REJECTED / HUMAN REVIEW)
#
# The router decides whether the claim is APPROVED, REJECTED, or routed to
# the Human Review Node. The Human Review Node is the terminal node for
# MANUAL_REVIEW claims; the actual reviewer action is captured by the
# Streamlit UI and applied via apply_human_review().
#
# Each node reads the shared ClaimState, performs simple deterministic
# business-rule checks using mock/sample data, updates its own output
# fields, appends its name to execution_path, and returns the state for the
# next node.
#
# Database persistence and authentication are intentionally left out of
# scope; an in-memory history in Streamlit session state is used instead.
# ---------------------------------------------------------------------------


# --------------------------- Mock Data ---------------------------
# Simple lookup tables so the workflow runs without a real database or
# external API. In a production system these would be replaced by actual
# policy and claims systems.

MOCK_POLICIES = {
    "POL-ACTIVE-12345": {
        "active": True,
        "premium_paid": True,
        "coverage_amount": 100_000.0,
    },
    "POL-INACTIVE-99999": {
        "active": False,
        "premium_paid": False,
        "coverage_amount": 0.0,
    },
}

# Default policy used when the submitted policy number is not in the mock
# table. Keeping it eligible lets the rest of the workflow run for demo
# purposes.
DEFAULT_POLICY = {
    "active": True,
    "premium_paid": True,
    "coverage_amount": 50_000.0,
}

# Required documents per claim type.
REQUIRED_DOCUMENTS = {
    "Motor": ["police fir", "repair estimate", "photo"],
    "Health": ["hospital report", "medical bill"],
    "Home": ["damage report", "repair bill", "photo"],
    "Travel": ["incident report", "receipt"],
    "Life": ["death certificate", "policy document"],
}

# Base risk score associated with each claim type.
CLAIM_TYPE_BASE_RISK = {
    "Motor": 20,
    "Health": 30,
    "Home": 25,
    "Travel": 15,
    "Life": 40,
}

# Suspicious keywords in the incident description.
FRAUD_KEYWORDS = ["fake", "staged", "fraudulent", "false", "fabricated"]


# --------------------------- Validation Node ---------------------------

def validation_node(state: ClaimState) -> ClaimState:
    """
    Claim Validation Node.

    Validates mandatory fields, claim amount, and incident date.
    Updates validation_status and validation_reason.
    """
    state["execution_path"] = (state.get("execution_path") or []) + ["validation_node"]

    errors = []

    if not state.get("customer_name") or not state["customer_name"].strip():
        errors.append("Customer Name is required.")

    if not state.get("policy_number") or not state["policy_number"].strip():
        errors.append("Policy Number is required.")

    if not state.get("claim_id") or not state["claim_id"].strip():
        errors.append("Claim ID is required.")

    if not state.get("claim_type"):
        errors.append("Claim Type is required.")

    if not state.get("description") or not state["description"].strip():
        errors.append("Incident Description is required.")

    claim_amount = state.get("claim_amount")
    if claim_amount is None or claim_amount <= 0:
        errors.append("Claim Amount must be greater than 0.")

    incident_date_str = state.get("incident_date")
    if incident_date_str:
        try:
            incident_date = datetime.datetime.strptime(
                incident_date_str, "%Y-%m-%d"
            ).date()
            if incident_date > datetime.date.today():
                errors.append("Incident Date cannot be in the future.")
        except ValueError:
            errors.append("Incident Date is invalid.")

    if errors:
        state["validation_status"] = "FAIL"
        state["validation_reason"] = " ".join(errors)
    else:
        state["validation_status"] = "PASS"
        state["validation_reason"] = "All mandatory fields are valid."

    return state


# --------------------------- Policy Verification Node ---------------------------

def policy_verification_node(state: ClaimState) -> ClaimState:
    """
    Policy Verification Node.

    Checks whether the submitted policy number is active, whether the
    premium has been paid, and what the coverage limit is.
    Updates policy_status, coverage_amount, and policy_eligible.
    """
    state["execution_path"] = (state.get("execution_path") or []) + ["policy_verification_node"]

    policy_number = state.get("policy_number", "")
    policy = MOCK_POLICIES.get(policy_number, DEFAULT_POLICY)

    active = policy["active"]
    premium_paid = policy["premium_paid"]
    coverage_amount = policy["coverage_amount"]

    state["coverage_amount"] = coverage_amount

    if not active:
        state["policy_status"] = "INACTIVE"
        state["policy_eligible"] = False
    elif not premium_paid:
        state["policy_status"] = "PREMIUM_DUE"
        state["policy_eligible"] = False
    else:
        state["policy_status"] = "ACTIVE"
        state["policy_eligible"] = True

    return state


# --------------------------- Document Verification Node ---------------------------

def document_verification_node(state: ClaimState) -> ClaimState:
    """
    Document Verification Node.

    Checks whether the uploaded documents contain the required documents
    for the given claim type.
    Updates document_status and missing_documents.
    """
    state["execution_path"] = (state.get("execution_path") or []) + ["document_verification_node"]

    claim_type = state.get("claim_type", "")
    uploaded_docs = state.get("documents_uploaded", [])

    required = REQUIRED_DOCUMENTS.get(claim_type, [])

    # Normalize uploaded file names: lowercase and remove common
    # separators so "police_fir.pdf" matches "police fir".
    uploaded_texts = [
        re.sub(r"[\-_]", " ", doc.lower()) for doc in uploaded_docs
    ]

    missing = []
    for req in required:
        req_words = req.lower().split()
        # A required document is considered present if all of its words
        # appear together in at least one uploaded file name.
        found = any(
            all(word in uploaded_text for word in req_words)
            for uploaded_text in uploaded_texts
        )
        if not found:
            missing.append(req)

    if missing:
        state["document_status"] = "INCOMPLETE"
        state["missing_documents"] = missing
    else:
        state["document_status"] = "COMPLETE"
        state["missing_documents"] = []

    return state


# --------------------------- Fraud Detection Node ---------------------------

def fraud_detection_node(state: ClaimState) -> ClaimState:
    """
    Fraud Detection Node.

    Applies simple rule-based fraud indicators:
      - very high claim amount
      - claim amount exceeds policy coverage
      - suspicious keywords in the description
    Updates fraud_score and fraud_indicators.
    """
    state["execution_path"] = (state.get("execution_path") or []) + ["fraud_detection_node"]

    indicators = []
    score = 0.0

    claim_amount = state.get("claim_amount") or 0.0
    coverage_amount = state.get("coverage_amount") or 0.0
    description = state.get("description", "").lower()

    # Indicator: unusually high claim amount.
    if claim_amount > 100_000:
        indicators.append("Claim amount exceeds typical threshold.")
        score += 25.0

    # Indicator: claim amount exceeds coverage.
    if coverage_amount > 0 and claim_amount > coverage_amount:
        indicators.append("Claim amount exceeds policy coverage.")
        score += 35.0

    # Indicator: suspicious keywords in description.
    for keyword in FRAUD_KEYWORDS:
        if keyword in description:
            indicators.append(f"Suspicious keyword detected: '{keyword}'.")
            score += 20.0
            break  # One keyword hit is enough for this simple demo.

    # Cap the score between 0 and 100.
    state["fraud_score"] = min(100.0, max(0.0, score))
    state["fraud_indicators"] = indicators

    return state


# --------------------------- Risk Assessment Node ---------------------------

def risk_assessment_node(state: ClaimState) -> ClaimState:
    """
    Risk Assessment Node.

    Calculates a risk score and risk level based on:
      - claim type base risk
      - fraud score
      - document completeness
      - policy eligibility
      - validation status
    Updates risk_score and risk_level.
    """
    state["execution_path"] = (state.get("execution_path") or []) + ["risk_assessment_node"]

    claim_type = state.get("claim_type", "")
    fraud_score = state.get("fraud_score") or 0.0
    policy_eligible = state.get("policy_eligible")
    document_status = state.get("document_status")
    validation_status = state.get("validation_status")

    score = float(CLAIM_TYPE_BASE_RISK.get(claim_type, 25))

    # Add half of the fraud score to the risk.
    score += fraud_score * 0.5

    # Incomplete documents increase risk.
    if document_status != "COMPLETE":
        score += 30.0

    # Ineligible policy significantly increases risk.
    if policy_eligible is False:
        score += 40.0

    # Validation failure increases risk.
    if validation_status != "PASS":
        score += 20.0

    # Keep the score within 0-100.
    score = min(100.0, max(0.0, score))

    state["risk_score"] = score

    if score < 40:
        state["risk_level"] = "LOW"
    elif score <= 70:
        state["risk_level"] = "MEDIUM"
    else:
        state["risk_level"] = "HIGH"

    return state


# --------------------------- Recommendation Node ---------------------------

def recommendation_node(state: ClaimState) -> ClaimState:
    """
    Recommendation Node.

    Generates a final recommendation based on the outputs of all prior
    nodes. The recommendation is followed by a conditional router that
    decides the actual terminal path.
    Updates recommendation and recommendation_reason.
    """
    state["execution_path"] = (state.get("execution_path") or []) + ["recommendation_node"]

    validation_status = state.get("validation_status")
    policy_eligible = state.get("policy_eligible")
    document_status = state.get("document_status")
    risk_level = state.get("risk_level")
    fraud_score = state.get("fraud_score") or 0.0
    missing_documents = state.get("missing_documents") or []

    if validation_status != "PASS":
        state["recommendation"] = "REJECTED"
        state["recommendation_reason"] = (
            "Validation failed: " + state.get("validation_reason", "")
        )
    elif policy_eligible is False:
        state["recommendation"] = "REJECTED"
        state["recommendation_reason"] = (
            "Policy is not eligible: " + state.get("policy_status", "")
        )
    elif document_status != "COMPLETE":
        state["recommendation"] = "MANUAL_REVIEW"
        state["recommendation_reason"] = (
            "Missing mandatory documents: " + ", ".join(missing_documents)
        )
    elif risk_level == "HIGH" or fraud_score > 60:
        state["recommendation"] = "MANUAL_REVIEW"
        state["recommendation_reason"] = (
            f"High risk ({risk_level}) or elevated fraud score ({fraud_score})."
        )
    elif risk_level == "MEDIUM":
        state["recommendation"] = "MANUAL_REVIEW"
        state["recommendation_reason"] = (
            f"Borderline risk level ({risk_level}); requires officer review."
        )
    else:
        state["recommendation"] = "APPROVED"
        state["recommendation_reason"] = (
            "Low risk, valid policy, complete documents, and no fraud indicators."
        )

    return state


# --------------------------- Conditional Router ---------------------------

def recommendation_router(state: ClaimState) -> str:
    """
    Conditional router that runs after the Recommendation Node.

    Uses the case-study routing rules to decide the terminal path:
      - Validation failed              -> REJECTED
      - Policy not eligible            -> REJECTED
      - Missing mandatory documents    -> HUMAN REVIEW
      - Fraud Score > 60               -> HUMAN REVIEW
      - Risk Score < 40                -> APPROVED
      - Risk Score 40-70               -> HUMAN REVIEW
      - Risk Score > 70                -> REJECTED

    Returns the name of the next node to execute.
    """
    validation_status = state.get("validation_status")
    policy_eligible = state.get("policy_eligible")
    document_status = state.get("document_status")
    fraud_score = state.get("fraud_score") or 0.0
    risk_score = state.get("risk_score") or 0.0

    if validation_status != "PASS":
        return "rejected_node"

    if policy_eligible is False:
        return "rejected_node"

    if document_status != "COMPLETE":
        return "human_review_node"

    if fraud_score > 60:
        return "human_review_node"

    if risk_score < 40:
        return "approved_node"

    if risk_score <= 70:
        return "human_review_node"

    return "rejected_node"


# --------------------------- Terminal Nodes ---------------------------

def approved_node(state: ClaimState) -> ClaimState:
    """
    Terminal node for approved claims.
    Sets final_decision to APPROVED and records the outcome in audit_log.
    """
    state["execution_path"] = (state.get("execution_path") or []) + ["approved_node"]
    state["final_decision"] = "APPROVED"
    state["audit_log"] = (state.get("audit_log") or []) + [
        "Claim APPROVED by automated workflow."
    ]
    return state


def rejected_node(state: ClaimState) -> ClaimState:
    """
    Terminal node for rejected claims.
    Sets final_decision to REJECTED and records the outcome in audit_log.
    """
    state["execution_path"] = (state.get("execution_path") or []) + ["rejected_node"]
    state["final_decision"] = "REJECTED"
    state["audit_log"] = (state.get("audit_log") or []) + [
        "Claim REJECTED by automated workflow."
    ]
    return state


def human_review_node(state: ClaimState) -> ClaimState:
    """
    Human Review Node.

    This is the terminal node for claims routed to MANUAL_REVIEW by the
    conditional router. It records that the claim reached human review and
    leaves final_decision as MANUAL_REVIEW so the Streamlit UI can collect
    the reviewer's decision and comments.

    The actual reviewer action (Approve / Reject / Request Additional
    Documents) is applied outside the graph via apply_human_review(),
    because it requires interactive human input that cannot be captured
    inside a stateless graph node.

    Updates final_decision, reviewer_decision placeholder, and audit_log.
    """
    state["execution_path"] = (state.get("execution_path") or []) + ["human_review_node"]
    state["final_decision"] = "MANUAL_REVIEW"
    state["reviewer_decision"] = "PENDING"
    state["audit_log"] = (state.get("audit_log") or []) + [
        "Claim routed to HUMAN REVIEW. Awaiting reviewer decision."
    ]
    return state


def apply_human_review(
    state: ClaimState, reviewer_decision: str, reviewer_comments: str
) -> ClaimState:
    """
    Apply a human reviewer's decision to a claim that reached the Human
    Review Node.

    reviewer_decision must be one of:
      - "APPROVED"
      - "REJECTED"
      - "REQUEST_ADDITIONAL_DOCUMENTS"

    Updates reviewer_decision, reviewer_comments, final_decision, and
    audit_log.
    """
    state["reviewer_decision"] = reviewer_decision
    state["reviewer_comments"] = reviewer_comments.strip()

    comments_text = reviewer_comments.strip() or "No comments provided."

    if reviewer_decision == "APPROVED":
        state["final_decision"] = "APPROVED"
        state["audit_log"] = (state.get("audit_log") or []) + [
            f"Human reviewer APPROVED the claim. Comments: {comments_text}"
        ]
    elif reviewer_decision == "REJECTED":
        state["final_decision"] = "REJECTED"
        state["audit_log"] = (state.get("audit_log") or []) + [
            f"Human reviewer REJECTED the claim. Comments: {comments_text}"
        ]
    elif reviewer_decision == "REQUEST_ADDITIONAL_DOCUMENTS":
        state["final_decision"] = "MANUAL_REVIEW"
        state["audit_log"] = (state.get("audit_log") or []) + [
            f"Human reviewer requested ADDITIONAL DOCUMENTS. Comments: {comments_text}"
        ]

    return state


# --------------------------- Build the StateGraph ---------------------------

graph_builder = StateGraph(ClaimState)

# Add all processing nodes required by Phase 5.
graph_builder.add_node("validation_node", validation_node)
graph_builder.add_node("policy_verification_node", policy_verification_node)
graph_builder.add_node("document_verification_node", document_verification_node)
graph_builder.add_node("fraud_detection_node", fraud_detection_node)
graph_builder.add_node("risk_assessment_node", risk_assessment_node)
graph_builder.add_node("recommendation_node", recommendation_node)

# Add terminal nodes for the three possible routing outcomes.
graph_builder.add_node("approved_node", approved_node)
graph_builder.add_node("rejected_node", rejected_node)
graph_builder.add_node("human_review_node", human_review_node)

# Define the linear execution order up to the recommendation node.
graph_builder.set_entry_point("validation_node")
graph_builder.add_edge("validation_node", "policy_verification_node")
graph_builder.add_edge("policy_verification_node", "document_verification_node")
graph_builder.add_edge("document_verification_node", "fraud_detection_node")
graph_builder.add_edge("fraud_detection_node", "risk_assessment_node")
graph_builder.add_edge("risk_assessment_node", "recommendation_node")

# After recommendation, use conditional routing to pick the terminal path.
graph_builder.add_conditional_edges(
    "recommendation_node",
    recommendation_router,
    {
        "approved_node": "approved_node",
        "rejected_node": "rejected_node",
        "human_review_node": "human_review_node",
    },
)

# Each terminal node ends the workflow.
graph_builder.add_edge("approved_node", END)
graph_builder.add_edge("rejected_node", END)
graph_builder.add_edge("human_review_node", END)

# Compile the graph so it can be invoked from the UI.
claim_graph = graph_builder.compile()
