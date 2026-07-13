# Insurance Claim Processing System - Learnings

This document is a beginner-friendly revision guide based on the actual implementation in this repository. It covers the Python, Streamlit, and LangGraph concepts used to build the Intelligent Insurance Claim Processing System.

---

## 1. Project Overview

### Business Problem

A leading insurance provider receives thousands of claims every month. Claim officers must validate claim data, verify policy coverage, detect fraud, review documents, and make final decisions. The current manual process is slow and inconsistent.

### Objective

Build a LangGraph-based multi-agent workflow where specialized graph nodes collaborate to process claims. A Streamlit UI lets users submit claims, view node outputs, perform manual reviews, and inspect the audit history.

### How It Works at a High Level

1. The user fills a claim form in Streamlit.
2. The form data is packed into a shared state object (`ClaimState`).
3. The state is passed through a LangGraph `StateGraph`.
4. Each node performs one check: validation, policy, documents, fraud, risk, recommendation.
5. A conditional router sends the claim to `APPROVED`, `REJECTED`, or `MANUAL_REVIEW`.
6. Claims sent to `MANUAL_REVIEW` can be reviewed by a human in the Streamlit UI.
7. The final state, including the audit log, is saved to an in-memory history.

### Complete Workflow

```
User
↓
Streamlit Claim Submission Form (app.py)
↓
Shared State (state.py)
↓
LangGraph StateGraph (workflow.py)
↓
Validation Node
↓
Policy Verification Node
↓
Document Verification Node
↓
Fraud Detection Node
↓
Risk Assessment Node
↓
Recommendation Node
↓
Conditional Router
↓         ↓            ↓
APPROVED  REJECTED  MANUAL_REVIEW
                     ↓
               Human Review Node
                     ↓
            Reviewer Action (Approve / Reject / Request Docs)
                     ↓
               Final Decision Updated
                     ↓
            Audit History (history.py + pages/3_Claim_History.py)
```

---

## 2. Phase-wise Learnings

### Phase 1: Basic Streamlit Claim Submission Form

#### Goal

Create a simple Streamlit form that collects all required claim details.

#### What Was Implemented

- A Streamlit application entry point: `app.py`.
- Input fields for customer name, policy number, claim ID, claim type, claim amount, incident date, and incident description.
- A file uploader for supporting documents.
- A submit button and basic input validation.
- Display of submitted values below the form.

#### What Changed From Previous Phase

There was no previous phase. This was the starting point.

#### Files Added / Modified

| File | Why It Exists | What Was Added |
|------|---------------|----------------|
| `app.py` | Main entry point of the Streamlit app | Claim submission form, validation, submitted-value display |
| `requirements.txt` | Lists Python dependencies | `streamlit>=1.30.0` |
| `README.md` | Project documentation | Setup and run instructions |

#### Beginner Concepts Learned

- Streamlit basics: `st.title()`, `st.markdown()`, `st.write()`.
- Streamlit forms: `st.form()` groups inputs and waits for a submit button.
- Input widgets: `st.text_input()`, `st.selectbox()`, `st.number_input()`, `st.date_input()`, `st.text_area()`, `st.file_uploader()`.
- Basic Python validation: checking required fields, numeric values, and dates.

#### Where To Look In The Code

- `app.py` lines 42–101: the claim submission form.
- `app.py` lines 110–139: basic validation logic.

#### Key Takeaway

A Streamlit form collects user input and only submits when the user clicks the button, similar to an HTML form.

---

### Phase 2: Shared State with TypedDict

#### Goal

Define a single shared data object that every LangGraph node will read from and write to.

#### What Was Implemented

- `state.py` with a `ClaimState` `TypedDict`.
- All fields needed for the claim and for node outputs.
- A factory function `create_claim_state(...)` that returns a fully initialized state dictionary.

#### What Changed From Previous Phase

- `app.py` was updated to build the shared state from the submitted form values.
- The state became the single source of truth passed into the workflow.

#### Files Added / Modified

| File | Why It Exists | What Was Added |
|------|---------------|----------------|
| `state.py` | Defines the shared state shape | `ClaimState` `TypedDict`, `create_claim_state(...)` |
| `app.py` | Uses the shared state | Code to populate `ClaimState` from form inputs |

#### Beginner Concepts Learned

- `TypedDict`: a lightweight way to give a dictionary a fixed shape and type hints.
- `NotRequired`: marks fields that may be empty when the state is first created.
- Shared state pattern: every node receives the same object, reads what it needs, and writes its own outputs.

#### Where To Look In The Code

- `state.py` lines 20–68: `ClaimState` definition.
- `state.py` lines 71–118: `create_claim_state(...)` factory.

#### Key Takeaway

`ClaimState` is like a DTO or data transfer object. It carries all information from the start of the workflow to the end.

---

### Phase 3: First LangGraph StateGraph with Validation Node

#### Goal

Introduce LangGraph by creating a minimal `StateGraph` with a single `validation_node`.

#### What Was Implemented

- `workflow.py` with a `StateGraph`.
- `validation_node` that checks mandatory fields and updates `validation_status`.
- `app.py` updated to invoke `claim_graph.invoke(claim_state)` and display the updated state.

#### What Changed From Previous Phase

- Added `workflow.py`.
- `app.py` now executes the LangGraph workflow and displays node results.
- `requirements.txt` updated to include `langgraph>=0.2.0`.

#### Files Added / Modified

| File | Why It Exists | What Was Added |
|------|---------------|----------------|
| `workflow.py` | Defines the LangGraph workflow | `StateGraph`, `validation_node`, graph compilation |
| `app.py` | Invokes the workflow | `claim_graph.invoke(claim_state)` and debug display |
| `requirements.txt` | Lists dependencies | `langgraph>=0.2.0` |

#### Beginner Concepts Learned

- `StateGraph`: a LangGraph class that builds a graph around a shared state.
- `graph_builder.add_node(...)`: registers a Python function as a graph node.
- `graph_builder.set_entry_point(...)`: sets the first node to run.
- `graph_builder.compile()`: compiles the graph into an executable object.
- `graph.invoke(state)`: runs the graph from the entry point to `END`.

#### Where To Look In The Code

- `workflow.py` lines 83–131: `validation_node`.
- `workflow.py` lines 520–526: graph builder setup and compilation.
- `app.py` lines 180–182: invoking the graph.

#### Key Takeaway

LangGraph executes Python functions as nodes, passing a shared state object from one node to the next.

---

### Phase 4/5: Full Workflow and Conditional Routing

#### Goal

Add all processing nodes and route claims to `APPROVED`, `REJECTED`, or `MANUAL_REVIEW` based on business rules.

#### What Was Implemented

- `policy_verification_node`, `document_verification_node`, `fraud_detection_node`, `risk_assessment_node`, and `recommendation_node`.
- `recommendation_router()` conditional router.
- Terminal nodes: `approved_node`, `rejected_node`, and `manual_review_node` (later renamed to `human_review_node` in Phase 6).
- `app.py` displays per-node outputs, final decision, workflow path, and audit log.

#### What Changed From Previous Phase

- The graph grew from one node to a full workflow.
- Conditional edges replaced the single linear path after `recommendation_node`.
- Terminal nodes set `final_decision` and append to `audit_log`.

#### Files Added / Modified

| File | Why It Exists / What Changed | What Was Added |
|------|------------------------------|----------------|
| `workflow.py` | Full multi-agent workflow | All processing nodes, router, terminal nodes, conditional edges |
| `app.py` | Display complete results | Per-node output expanders, final decision, audit log |
| `_phase5_test.py` | Verify routing paths | Test cases for approved, rejected, and manual review paths |

#### Beginner Concepts Learned

- Conditional routing with `add_conditional_edges(source_node, router_function, mapping)`.
- A router function reads the state and returns the name of the next node.
- Terminal nodes end the graph by connecting to `END`.
- Mock data can replace real databases for learning and demos.

#### Where To Look In The Code

- `workflow.py` lines 136–363: all processing nodes.
- `workflow.py` lines 368–394: `recommendation_router()`.
- `workflow.py` lines 528–545: conditional edges and terminal edges.
- `app.py` lines 195–228: processing results and final decision display.

#### Key Takeaway

Conditional edges let the graph make decisions. The router is just a Python function that inspects the state and returns the next node's name.

---

### Phase 6: Human Review Node and Remaining Streamlit Pages

#### Goal

Add the Human Review Node, Manual Review Queue, Claim History / Audit Trail, and in-memory claim history.

#### What Was Implemented

- `human_review_node` as the terminal node for `MANUAL_REVIEW`.
- `apply_human_review()` helper that captures reviewer decisions and comments.
- `history.py` for in-memory session state history.
- `pages/1_Agent_Dashboard.py`, `pages/2_Manual_Review_Queue.py`, and `pages/3_Claim_History.py`.
- `execution_path` added to `ClaimState` so the audit trail can show the exact path.

#### What Changed From Previous Phase

- `manual_review_node` renamed to `human_review_node`.
- Added `apply_human_review()`.
- Added `execution_path` to `state.py`.
- Added `history.py` and three new Streamlit pages.
- `app.py` shows a human review form when a claim is routed to `MANUAL_REVIEW`.

#### Files Added / Modified

| File | Why It Exists | What Was Added |
|------|---------------|----------------|
| `state.py` | Track graph path | `execution_path` field and initialization |
| `workflow.py` | Human review and execution tracking | `human_review_node`, `apply_human_review()`, execution path updates in every node |
| `history.py` | In-memory shared history | Session state helpers: `initialize_history()`, `get_history()`, `add_or_update_claim()`, `get_manual_review_queue()` |
| `app.py` | Capture reviewer action on submission | Human review form after `MANUAL_REVIEW` |
| `pages/1_Agent_Dashboard.py` | Page 2: explainability | Node outputs and graph progression display |
| `pages/2_Manual_Review_Queue.py` | Page 3: HITL queue | List pending claims and reviewer actions |
| `pages/3_Claim_History.py` | Page 4: audit trail | Full claim history with timestamps |
| `_phase6_test.py` | Sample test data | Test cases for all three routing paths |

#### Beginner Concepts Learned

- Streamlit session state: a dictionary-like store that persists across reruns and across pages.
- Streamlit multi-page apps: files inside a `pages/` folder automatically appear in the sidebar.
- Human-in-the-loop: the graph can route to a terminal node, and the UI can collect human input afterward.
- Execution path tracking: each node appends its name to a list to show the route taken.

#### Where To Look In The Code

- `workflow.py` lines 438–503: human review node and helper.
- `history.py` lines 22–78: history management.
- `app.py` lines 249–318: human review form on the submission page.
- `pages/2_Manual_Review_Queue.py` lines 37–104: queue and reviewer actions.
- `pages/3_Claim_History.py` lines 30–91: audit trail.

#### Key Takeaway

A Human Review Node is a terminal node that flags a claim for human attention. The actual review action is captured in the Streamlit UI and applied to the same shared state.

---

## 3. LangGraph Concepts Learned

### Shared State

In this project, the shared state is `ClaimState` defined in `state.py`. Every node receives the same dictionary, reads what it needs, and writes its own output fields. For example, `policy_verification_node` reads `policy_number` and writes `policy_status`, `coverage_amount`, and `policy_eligible`.

### TypedDict

`ClaimState` is a `TypedDict` from Python's `typing` module. It gives the dictionary a fixed shape and type hints without requiring a full class. `NotRequired` is used for fields populated later by nodes.

See: `state.py` lines 20–68.

### StateGraph

`StateGraph(ClaimState)` in `workflow.py` line 517 creates a graph where every node receives and returns a `ClaimState`. It is the main orchestrator.

### Node

A node is a Python function with the signature `def node_name(state: ClaimState) -> ClaimState`. It reads the state, performs work, updates fields, and returns the state. Example: `validation_node` in `workflow.py` lines 83–131.

### Edge

An edge connects two nodes in a fixed order. Example from `workflow.py` lines 521–525:

```python
graph_builder.add_edge("validation_node", "policy_verification_node")
```

This means after `validation_node` finishes, `policy_verification_node` runs next.

### Conditional Edge

A conditional edge picks the next node based on state. In `workflow.py` lines 528–536:

```python
graph_builder.add_conditional_edges(
    "recommendation_node",
    recommendation_router,
    {
        "approved_node": "approved_node",
        "rejected_node": "rejected_node",
        "human_review_node": "human_review_node",
    },
)
```

`recommendation_router()` returns one of the keys, and LangGraph routes to the matching node.

### START

`graph_builder.set_entry_point("validation_node")` in `workflow.py` line 520 marks the first node to run when `claim_graph.invoke()` is called.

### END

`END` is a LangGraph constant that tells the graph to stop. Terminal nodes connect to it:

```python
graph_builder.add_edge("approved_node", END)
```

See `workflow.py` lines 539–541.

### graph.invoke()

`claim_graph.invoke(claim_state)` in `app.py` line 182 runs the graph from `START` to `END` and returns the final state. The returned dictionary contains all updates made by every node.

---

## 4. Streamlit Concepts Learned

### Forms

`st.form("claim_submission_form")` in `app.py` line 54 groups related input widgets. The form only submits when `st.form_submit_button("Submit Claim")` is clicked. This prevents the app from rerunning on every keystroke.

### Input Widgets

The project uses:

- `st.text_input()` for text fields like Customer Name.
- `st.selectbox()` for the Claim Type dropdown.
- `st.number_input()` for Claim Amount.
- `st.date_input()` for Incident Date.
- `st.text_area()` for Incident Description.
- `st.file_uploader(..., accept_multiple_files=True)` for uploading documents.

See `app.py` lines 54–101.

### File Upload

`st.file_uploader` returns a list of uploaded file objects. The code extracts file names with:

```python
[doc.name for doc in uploaded_documents]
```

See `app.py` lines 94–98 and 177.

### Buttons

- `st.form_submit_button("Submit Claim")` submits the claim form.
- `st.form_submit_button("Submit Review")` submits the human review form.

Buttons are used inside forms so the app only processes input when the user is ready.

### Session State

Streamlit session state is used in `history.py` to store claim history across reruns and pages. Example:

```python
if "claim_history" not in st.session_state:
    st.session_state["claim_history"] = []
```

See `history.py` lines 22–28.

### Navigation

The project uses Streamlit's multi-page app convention. Files inside `pages/` automatically appear in the sidebar:

- `app.py` is the main Claim Submission page.
- `pages/1_Agent_Dashboard.py` is the Agent Dashboard.
- `pages/2_Manual_Review_Queue.py` is the Manual Review Queue.
- `pages/3_Claim_History.py` is the Claim History.

### Displaying Results

The project uses:

- `st.success()`, `st.error()`, `st.warning()`, `st.info()` for status messages.
- `st.subheader()` and `st.markdown()` for headings.
- `st.write()` for key-value pairs.
- `st.expander()` to hide detailed node outputs until the user wants to see them.
- `st.json()` for raw state debugging.

See `app.py` lines 190–228 and `pages/1_Agent_Dashboard.py`.

---

## 5. Node Responsibilities

### Validation Node

- **Purpose:** Check that all mandatory fields are present and valid.
- **Input:** `ClaimState` with submitted claim data.
- **Output:** `validation_status` (`PASS` or `FAIL`) and `validation_reason`.
- **State fields updated:** `validation_status`, `validation_reason`, `execution_path`.
- **File:** `workflow.py` lines 83–131.

### Policy Verification Node

- **Purpose:** Check if the policy is active, premium is paid, and what the coverage limit is.
- **Input:** `ClaimState`.
- **Output:** `policy_status`, `coverage_amount`, `policy_eligible`.
- **State fields updated:** `policy_status`, `coverage_amount`, `policy_eligible`, `execution_path`.
- **File:** `workflow.py` lines 136–165.

### Document Verification Node

- **Purpose:** Check whether the uploaded documents include the required documents for the claim type.
- **Input:** `ClaimState`.
- **Output:** `document_status` (`COMPLETE` or `INCOMPLETE`) and `missing_documents`.
- **State fields updated:** `document_status`, `missing_documents`, `execution_path`.
- **File:** `workflow.py` lines 170–210.

### Fraud Detection Node

- **Purpose:** Detect suspicious patterns based on claim amount, coverage, and keywords in the description.
- **Input:** `ClaimState`.
- **Output:** `fraud_score` and `fraud_indicators`.
- **State fields updated:** `fraud_score`, `fraud_indicators`, `execution_path`.
- **File:** `workflow.py` lines 215–255.

### Risk Assessment Node

- **Purpose:** Calculate a risk score and risk level using claim type, fraud score, document status, policy eligibility, and validation status.
- **Input:** `ClaimState`.
- **Output:** `risk_score` and `risk_level` (`LOW`, `MEDIUM`, `HIGH`).
- **State fields updated:** `risk_score`, `risk_level`, `execution_path`.
- **File:** `workflow.py` lines 260–309.

### Recommendation Node

- **Purpose:** Generate an AI recommendation based on all prior node outputs.
- **Input:** `ClaimState`.
- **Output:** `recommendation` (`APPROVED`, `REJECTED`, `MANUAL_REVIEW`) and `recommendation_reason`.
- **State fields updated:** `recommendation`, `recommendation_reason`, `execution_path`.
- **File:** `workflow.py` lines 314–363.

### Human Review Node

- **Purpose:** Terminal node for claims routed to `MANUAL_REVIEW`. Records that the claim reached human review.
- **Input:** `ClaimState`.
- **Output:** `final_decision = "MANUAL_REVIEW"`, `reviewer_decision = "PENDING"`, audit log entry.
- **State fields updated:** `final_decision`, `reviewer_decision`, `audit_log`, `execution_path`.
- **File:** `workflow.py` lines 438–460.

The actual reviewer action is applied by `apply_human_review()` in `workflow.py` lines 463–503, which is called from the Streamlit UI.

---

## 6. End-to-End Execution Flow

Let's walk through a sample Health claim that is missing a required document.

1. **User opens `app.py`** in the browser.
2. **User fills the form:**
   - Customer Name: Alice
   - Policy Number: `POL-ACTIVE-12345`
   - Claim ID: `CLM-001`
   - Claim Type: Health
   - Claim Amount: 15000
   - Incident Date: 2026-07-10
   - Description: Hospitalization
   - Documents uploaded: `hospital report.pdf` only
3. **User clicks Submit Claim.**
4. **`app.py`** validates the inputs. No errors.
5. **`app.py`** calls `create_claim_state(...)` to build a `ClaimState`.
6. **`app.py`** calls `claim_graph.invoke(claim_state)`.
7. **`validation_node`** runs and sets `validation_status = "PASS"`.
8. **`policy_verification_node`** runs, finds the active policy, and sets `policy_eligible = True`.
9. **`document_verification_node`** runs. Health requires `hospital report` and `medical bill`. Only `hospital report` is found, so it sets `document_status = "INCOMPLETE"` and `missing_documents = ["medical bill"]`.
10. **`fraud_detection_node`** runs. No high amount or suspicious keywords, so `fraud_score = 0.0`.
11. **`risk_assessment_node`** runs. Because documents are incomplete, it adds 30 to the base risk. `risk_score` becomes 60, so `risk_level = "MEDIUM"`.
12. **`recommendation_node`** runs. Because documents are incomplete, it sets `recommendation = "MANUAL_REVIEW"`.
13. **`recommendation_router()`** runs. Because `document_status != "COMPLETE"`, it returns `"human_review_node"`.
14. **`human_review_node`** runs. It sets `final_decision = "MANUAL_REVIEW"` and appends to `audit_log`.
15. The graph reaches `END`.
16. **`app.py`** receives the updated state and saves it to history via `add_or_update_claim(updated_state)`.
17. **`app.py`** displays the final decision as `MANUAL_REVIEW` and shows the Human Review form.
18. The reviewer opens `pages/2_Manual_Review_Queue.py`, sees the claim, and clicks **Approve**.
19. **`apply_human_review()`** sets `reviewer_decision = "APPROVED"`, updates `final_decision = "APPROVED"`, and appends to `audit_log`.
20. The updated state is saved to history.
21. The reviewer opens `pages/3_Claim_History.py` and sees the complete audit trail.

---

## 7. Project Structure

```
.
├── app.py                              # Main Streamlit page: Claim Submission
├── pages/
│   ├── 1_Agent_Dashboard.py            # Page 2: Node outputs and graph progression
│   ├── 2_Manual_Review_Queue.py        # Page 3: Human review queue
│   └── 3_Claim_History.py              # Page 4: Audit trail
├── state.py                            # Shared state (TypedDict)
├── workflow.py                         # LangGraph StateGraph and all nodes
├── history.py                          # In-memory claim history helpers
├── requirements.txt                    # Python dependencies
├── README.md                           # User-facing project documentation
├── LEARNINGS.md                        # This beginner learning guide
├── _phase4_test.py                     # Phase 4 test script
├── _phase5_test.py                     # Phase 5 test script
├── _phase6_test.py                     # Phase 6 sample test cases
└── .idea/                              # IDE configuration (not part of the app)
```

### Why Each File Exists

- `app.py`: Entry point. Builds the form, invokes the workflow, displays results, and shows the human review form.
- `pages/*.py`: Additional Streamlit pages that appear in the sidebar.
- `state.py`: Defines the shape of the shared state so all nodes agree on the data structure.
- `workflow.py`: Contains all LangGraph nodes, routing logic, graph construction, and compilation.
- `history.py`: Manages the in-memory claim history using Streamlit session state.
- `requirements.txt`: Lists `streamlit` and `langgraph` so others can install dependencies.
- `README.md`: Instructions for setup, running, and using the app.
- `_phase*_test.py`: Small scripts that exercise different routing paths.

---

## 8. Mapping to the Case Study

| Requirement | Implemented In | Status |
|-------------|----------------|--------|
| Streamlit claim submission portal | `app.py` | ✅ Implemented |
| LangGraph `StateGraph` orchestration | `workflow.py` | ✅ Implemented |
| Each agent as an independent LangGraph node | `workflow.py` | ✅ Implemented |
| Shared graph state | `state.py` | ✅ Implemented |
| Conditional routing to `APPROVED` / `REJECTED` / `MANUAL_REVIEW` | `workflow.py` `recommendation_router()` | ✅ Implemented |
| Human-In-The-Loop review | `workflow.py` `human_review_node`, `apply_human_review()`; `pages/2_Manual_Review_Queue.py`; `app.py` | ✅ Implemented |
| Claim Validation Node | `workflow.py` `validation_node` | ✅ Implemented |
| Policy Verification Node | `workflow.py` `policy_verification_node` | ✅ Implemented |
| Document Verification Node | `workflow.py` `document_verification_node` | ✅ Implemented |
| Fraud Detection Node | `workflow.py` `fraud_detection_node` | ✅ Implemented |
| Risk Assessment Node | `workflow.py` `risk_assessment_node` | ✅ Implemented |
| Recommendation Node | `workflow.py` `recommendation_node` | ✅ Implemented |
| Human Review Node | `workflow.py` `human_review_node` | ✅ Implemented |
| Page 1 - Claim Submission | `app.py` | ✅ Implemented |
| Page 2 - Agent Dashboard | `pages/1_Agent_Dashboard.py` | ✅ Implemented |
| Page 3 - Manual Review Queue | `pages/2_Manual_Review_Queue.py` | ✅ Implemented |
| Page 4 - Claim History / Audit Trail | `pages/3_Claim_History.py` | ✅ Implemented |
| Sample test data | `_phase6_test.py` | ✅ Implemented |
| README with setup and demo instructions | `README.md` | ✅ Implemented |
| Optional Checkpointer | Not implemented | ⚠ Optional |
| Database persistence | Not implemented; in-memory history used instead | ⚠ Optional |
| Authentication | Not implemented | ⚠ Optional |

---

## 9. Revision Guide

If you have only 30 minutes before a demo or interview, read these files in this order:

### 1. `state.py` (2 minutes)

**Why:** It defines the shared state that connects the UI and every node.
**What to understand:** `ClaimState` fields and why `NotRequired` is used.

### 2. `workflow.py` (10 minutes)

**Why:** It contains the entire LangGraph workflow.
**What to understand:**
- The order of nodes.
- What each node reads and writes.
- How `recommendation_router()` decides the next path.
- How terminal nodes and `END` work.
- How `apply_human_review()` updates the final decision.

### 3. `app.py` (8 minutes)

**Why:** It shows how the UI collects input and runs the graph.
**What to understand:**
- How the form is built.
- How `claim_graph.invoke(claim_state)` is called.
- How results are displayed.
- How the human review form appears for `MANUAL_REVIEW` claims.

### 4. `history.py` (3 minutes)

**Why:** It explains how claim history is shared across pages.
**What to understand:** Streamlit session state as a simple in-memory store.

### 5. `pages/2_Manual_Review_Queue.py` and `pages/3_Claim_History.py` (5 minutes)

**Why:** They demonstrate the HITL flow and audit trail.
**What to understand:** How claims are filtered and how reviewer actions update history.

### 6. `_phase6_test.py` (2 minutes)

**Why:** It gives concrete examples of approved, rejected, and manual-review claims.
**What to understand:** The sample inputs and expected routing.

---

## 10. Beginner Cheat Sheet

### How Streamlit Starts

Run `streamlit run app.py`. Streamlit starts a local web server, usually at `http://localhost:8501`.

### How Shared State Works

- `state.py` defines `ClaimState`.
- `app.py` creates a `ClaimState` dictionary from the form.
- Every LangGraph node receives the same dictionary, reads from it, and writes to it.

### How LangGraph Executes

1. `graph_builder = StateGraph(ClaimState)` creates the graph.
2. `add_node()` registers functions as nodes.
3. `add_edge()` connects nodes in order.
4. `add_conditional_edges()` connects a node to multiple possible next nodes.
5. `compile()` builds the executable graph.
6. `invoke(state)` runs the graph and returns the final state.

### How Nodes Communicate

Nodes do not call each other directly. They communicate by reading from and writing to the same `ClaimState` object.

### How Conditional Routing Works

`recommendation_router()` inspects the state after the Recommendation Node and returns the name of the next node. The mapping in `add_conditional_edges()` translates that name into the actual node to run.

### How Human Review Works

1. The router sends the claim to `human_review_node`.
2. `human_review_node` sets `final_decision = "MANUAL_REVIEW"`.
3. The Streamlit UI shows the claim in the Manual Review Queue.
4. A reviewer selects **Approve**, **Reject**, or **Request Additional Documents**.
5. `apply_human_review()` updates `reviewer_decision`, `reviewer_comments`, `final_decision`, and `audit_log`.

### How Audit History Works

- `history.py` stores claims in `st.session_state["claim_history"]`.
- Every submitted claim and every review action updates the history.
- `pages/3_Claim_History.py` reads the history and displays the full audit trail.

---

## 11. Glossary

- **Shared State:** A single dictionary (`ClaimState`) that carries data through the entire LangGraph workflow. All nodes read from it and write to it.
- **Node:** A Python function in the LangGraph workflow that performs one task, such as validation or fraud detection.
- **Graph:** The complete set of nodes and edges that define the claim processing flow.
- **StateGraph:** A LangGraph class that builds a graph around a shared state type.
- **Conditional Routing:** Choosing the next node based on values in the shared state, such as routing to `REJECTED` when validation fails.
- **Fraud Score:** A numeric score calculated by the Fraud Detection Node based on claim amount, coverage, and suspicious keywords.
- **Risk Score:** A numeric score calculated by the Risk Assessment Node based on fraud score, document status, policy eligibility, and claim type.
- **Recommendation:** The AI-generated suggestion (`APPROVED`, `REJECTED`, or `MANUAL_REVIEW`) produced by the Recommendation Node.
- **Manual Review:** A routing outcome where a human reviewer must inspect the claim and make the final decision.
- **Audit Trail:** A record of every step the claim took, including node outputs, reviewer decisions, and timestamps, shown in `pages/3_Claim_History.py`.

---

## 12. Final Reflection

### What I Learned

This project taught me how to combine Streamlit and LangGraph into a working application. The most important idea is the shared state: each node is a simple Python function that reads from and writes to the same dictionary, and LangGraph handles the execution order.

I also learned that human-in-the-loop review does not require a complex pause/resume mechanism. In this project, the graph routes to a terminal node, and the Streamlit UI captures the human decision afterward.

### Most Important Concepts

1. **Shared `TypedDict` state** — the contract between UI and all nodes.
2. **LangGraph `StateGraph`** — how nodes and edges are wired together.
3. **Conditional routing** — how business rules decide the claim path.
4. **Streamlit session state** — how to share data across pages and reruns.

### Files to Revisit First for Another LangGraph App

1. `state.py` — define the shared state first.
2. `workflow.py` — build the graph nodes and routing.
3. `app.py` — wire the graph into a Streamlit UI.
4. `history.py` — add in-memory state persistence if needed.

If I build another LangGraph application, I will start by designing the shared state, then add one node at a time, and finally add conditional routing.
