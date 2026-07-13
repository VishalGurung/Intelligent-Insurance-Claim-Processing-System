from workflow import claim_graph
from state import create_claim_state


def run(name, **kwargs):
    s = create_claim_state(**kwargs)
    result = claim_graph.invoke(s)
    print(f"--- {name} ---")
    print(f"Validation: {result['validation_status']} - {result['validation_reason']}")
    print(f"Policy: {result['policy_status']} - eligible={result['policy_eligible']} - coverage={result['coverage_amount']}")
    print(f"Documents: {result['document_status']} - missing={result['missing_documents']}")
    print(f"Fraud: score={result['fraud_score']} - indicators={result['fraud_indicators']}")
    print(f"Risk: score={result['risk_score']} - level={result['risk_level']}")
    print(f"Recommendation: {result['recommendation']} - {result['recommendation_reason']}")
    print()


run(
    "Inactive policy",
    claim_id="CLM-002",
    customer_name="Bob",
    policy_number="POL-INACTIVE-99999",
    claim_type="Motor",
    claim_amount=5000.0,
    incident_date="2026-07-10",
    description="Accident",
    documents_uploaded=["police_fir.pdf", "repair_estimate.pdf", "photo.jpg"],
)

run(
    "High fraud",
    claim_id="CLM-003",
    customer_name="Charlie",
    policy_number="POL-ACTIVE-12345",
    claim_type="Motor",
    claim_amount=150000.0,
    incident_date="2026-07-10",
    description="This is a staged fake accident",
    documents_uploaded=["police_fir.pdf", "repair_estimate.pdf", "photo.jpg"],
)

run(
    "Missing documents",
    claim_id="CLM-004",
    customer_name="Diana",
    policy_number="POL-ACTIVE-12345",
    claim_type="Health",
    claim_amount=5000.0,
    incident_date="2026-07-10",
    description="Hospital visit",
    documents_uploaded=["photo.jpg"],
)

run(
    "Validation failure",
    claim_id="",
    customer_name="",
    policy_number="POL-ACTIVE-12345",
    claim_type="Motor",
    claim_amount=-100.0,
    incident_date="2026-07-10",
    description="",
    documents_uploaded=[],
)
