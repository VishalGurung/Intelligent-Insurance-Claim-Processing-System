from workflow import claim_graph
from state import create_claim_state


def run(name, **kwargs):
    s = create_claim_state(**kwargs)
    result = claim_graph.invoke(s)
    print(f"--- {name} ---")
    print(f"Validation: {result['validation_status']}")
    print(f"Policy Eligible: {result['policy_eligible']}")
    print(f"Documents: {result['document_status']}")
    print(f"Fraud Score: {result['fraud_score']}")
    print(f"Risk Score: {result['risk_score']} ({result['risk_level']})")
    print(f"Recommendation: {result['recommendation']}")
    print(f"FINAL DECISION: {result['final_decision']}")
    print(f"Audit Log: {result['audit_log']}")
    print()


# APPROVED path: valid claim, low risk
run(
    "APPROVED path",
    claim_id="CLM-001",
    customer_name="Alice",
    policy_number="POL-ACTIVE-12345",
    claim_type="Motor",
    claim_amount=5000.0,
    incident_date="2026-07-10",
    description="Car accident",
    documents_uploaded=["police_fir.pdf", "repair_estimate.pdf", "photo.jpg"],
)

# REJECTED path: inactive policy
run(
    "REJECTED path - inactive policy",
    claim_id="CLM-002",
    customer_name="Bob",
    policy_number="POL-INACTIVE-99999",
    claim_type="Motor",
    claim_amount=5000.0,
    incident_date="2026-07-10",
    description="Accident",
    documents_uploaded=["police_fir.pdf", "repair_estimate.pdf", "photo.jpg"],
)

# MANUAL_REVIEW path: missing documents
run(
    "MANUAL_REVIEW path - missing documents",
    claim_id="CLM-003",
    customer_name="Charlie",
    policy_number="POL-ACTIVE-12345",
    claim_type="Health",
    claim_amount=5000.0,
    incident_date="2026-07-10",
    description="Hospital visit",
    documents_uploaded=["photo.jpg"],
)

# REJECTED path: high risk (>70)
run(
    "REJECTED path - high risk",
    claim_id="CLM-004",
    customer_name="Diana",
    policy_number="POL-ACTIVE-12345",
    claim_type="Motor",
    claim_amount=200000.0,
    incident_date="2026-07-10",
    description="Staged accident",
    documents_uploaded=["police_fir.pdf", "repair_estimate.pdf", "photo.jpg"],
)
