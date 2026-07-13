from typing import List, NotRequired, TypedDict


# ---------------------------------------------------------------------------
# Phase 2: Shared Insurance Claim State
# ---------------------------------------------------------------------------
# This module defines the single shared state object that every LangGraph
# node will read from and write to. It is implemented as a TypedDict, which
# is a lightweight way to give a plain dictionary a fixed shape and type hints.
#
# Think of ClaimState like a DTO (Data Transfer Object) or entity class in
# Java Spring Boot: it is a container that carries all the information the
# workflow needs from start to finish.
#
# Fields that are populated later by the LangGraph nodes are marked with
# NotRequired so they can be left empty during Phase 2.
# ---------------------------------------------------------------------------


class ClaimState(TypedDict):
    """Shared state for the insurance claim processing workflow."""

    # ------------------- Claim information (submitted from UI) -------------------
    claim_id: str
    customer_name: str
    policy_number: str
    claim_type: str
    claim_amount: float
    incident_date: str  # Stored as ISO date string (YYYY-MM-DD)
    description: str
    documents_uploaded: List[str]  # Names of uploaded files

    # ------------------- Outputs from graph nodes -------------------
    # Validation Node
    validation_status: NotRequired[str]
    validation_reason: NotRequired[str]

    # Policy Verification Node
    policy_status: NotRequired[str]
    coverage_amount: NotRequired[float]
    policy_eligible: NotRequired[bool]

    # Document Verification Node
    missing_documents: NotRequired[List[str]]
    document_status: NotRequired[str]

    # Fraud Detection Node
    fraud_score: NotRequired[float]
    fraud_indicators: NotRequired[List[str]]

    # Risk Assessment Node
    risk_score: NotRequired[float]
    risk_level: NotRequired[str]

    # Recommendation Node
    recommendation: NotRequired[str]
    recommendation_reason: NotRequired[str]

    # Human Review Node
    reviewer_decision: NotRequired[str]
    reviewer_comments: NotRequired[str]

    # Execution path through the LangGraph workflow
    execution_path: NotRequired[List[str]]

    # Final Decision and Audit
    final_decision: NotRequired[str]
    audit_log: NotRequired[List[str]]


def create_claim_state(
    claim_id: str = "",
    customer_name: str = "",
    policy_number: str = "",
    claim_type: str = "",
    claim_amount: float = 0.0,
    incident_date: str = "",
    description: str = "",
    documents_uploaded: List[str] = None,
) -> ClaimState:
    """
    Factory function that creates a new ClaimState dictionary.

    All node outputs are initialized to empty/default values so that the
    dictionary always has the same shape. This avoids KeyError surprises when
    nodes read fields that have not been populated yet.
    """
    if documents_uploaded is None:
        documents_uploaded = []

    return ClaimState(
        claim_id=claim_id,
        customer_name=customer_name,
        policy_number=policy_number,
        claim_type=claim_type,
        claim_amount=claim_amount,
        incident_date=incident_date,
        description=description,
        documents_uploaded=documents_uploaded,
        validation_status=None,
        validation_reason=None,
        policy_status=None,
        coverage_amount=None,
        policy_eligible=None,
        missing_documents=None,
        document_status=None,
        fraud_score=None,
        fraud_indicators=None,
        risk_score=None,
        risk_level=None,
        recommendation=None,
        recommendation_reason=None,
        reviewer_decision=None,
        reviewer_comments=None,
        execution_path=None,
        final_decision=None,
        audit_log=None,
    )
