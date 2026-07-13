# Intelligent Insurance Claim Processing System

A Streamlit-based insurance claim submission portal powered by a LangGraph multi-agent workflow for claim validation, policy verification, fraud detection, risk assessment, and human-in-the-loop review.

## Case Study

This project follows the **Multi-Agent BFSI Case Study: Intelligent Insurance Claim Processing System** which uses:

- **LangGraph** `StateGraph` for orchestrating claim-processing agents
- **Streamlit** for the claim submission and review UI
- **Human-In-The-Loop (HITL)** review for risky or incomplete claims

The final system will route claims to `APPROVED`, `REJECTED`, or `MANUAL_REVIEW` based on validation, policy eligibility, fraud score, risk score, and document status.

## Phase 6 Scope

This phase completes the case-study requirements by adding the Human Review Node and the remaining Streamlit pages:

- `workflow.py` now routes claims to `approved_node`, `rejected_node`, or `human_review_node`
- `human_review_node` is the terminal node for claims routed to `MANUAL_REVIEW`
- `apply_human_review()` captures reviewer decisions (`APPROVED`, `REJECTED`, `REQUEST_ADDITIONAL_DOCUMENTS`) and comments, then updates `final_decision` and `audit_log`
- Each node now appends its name to `execution_path` so the audit trail can show the exact graph path followed
- `history.py` provides an in-memory claim history using Streamlit session state
- New Streamlit multi-page app pages:
  - `pages/1_Agent_Dashboard.py` - Node outputs and graph progression
  - `pages/2_Manual_Review_Queue.py` - Claims routed to human review with reviewer actions
  - `pages/3_Claim_History.py` - Complete audit trail with timestamps

Graph flow:
`START -> Validation -> Policy -> Documents -> Fraud -> Risk -> Recommendation -> Conditional Router -> (APPROVED / REJECTED / HUMAN REVIEW) -> END`

**Intentionally out of scope:** Database persistence, authentication, and the optional LangGraph checkpointer.

## Project Structure

```
.
├── app.py                              # Page 1: Claim Submission
├── pages/
│   ├── 1_Agent_Dashboard.py            # Page 2: Node outputs and graph progression
│   ├── 2_Manual_Review_Queue.py        # Page 3: Human review queue and actions
│   └── 3_Claim_History.py              # Page 4: Audit trail with timestamps
├── state.py                            # Shared typed claim state (TypedDict)
├── workflow.py                         # LangGraph StateGraph with all nodes
├── history.py                          # In-memory session state claim history
├── requirements.txt                    # Python dependencies
└── README.md                           # Project documentation
```

## State Model

`state.py` defines `ClaimState`, a `TypedDict` that holds every field needed by the case study:

- Claim information (submitted from the UI)
- Validation results
- Policy verification results
- Document verification results
- Fraud score and indicators
- Risk score and level
- Recommendation and reason
- Human review decision and comments
- Execution path through the graph
- Final decision and audit log

`create_claim_state(...)` returns a fully initialized dictionary with all keys present, setting node outputs to `None` until they are populated by the workflow. This makes the state safe to pass between graph nodes without `KeyError` surprises.

## Prerequisites

- Python 3.10 or later
- pip (Python package installer)

## Setup Instructions

1. Open a terminal in the project directory.

2. (Optional) Create and activate a virtual environment:

   ```bash
   python -m venv venv
   ```

   On Windows:

   ```bash
   venv\Scripts\activate
   ```

   On macOS/Linux:

   ```bash
   source venv/bin/activate
   ```

3. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## How to Run the Application

Run the following command from the project directory:

```bash
streamlit run app.py
```

Streamlit will start a local web server and open the application in your default browser. If it does not open automatically, use the URL shown in the terminal (usually `http://localhost:8501`).

Use the sidebar to navigate between pages:

1. **Claim Submission** - Submit a new claim and see automated processing results.
2. **Agent Dashboard** - Inspect node outputs and graph progression for processed claims.
3. **Manual Review Queue** - Review claims routed to human review and take reviewer actions.
4. **Claim History** - View the complete audit trail for all processed claims.

## How to Use

1. Navigate to the **Claim Submission** page.
2. Fill in the customer and claim details.
3. Select the claim type from the dropdown.
4. Upload any relevant documents (hospital report, repair bill, police FIR, images, etc.).
5. Click **Submit Claim**.
6. The application will validate the input, run the LangGraph workflow, and display the results.
7. If the claim is routed to **MANUAL_REVIEW**, use the Human Review form to Approve, Reject, or Request Additional Documents.
8. Use the **Manual Review Queue** page to review any pending claims.
9. Use the **Claim History** page to inspect the full audit trail.
