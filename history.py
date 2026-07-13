# ---------------------------------------------------------------------------
# Phase 6: In-Memory Claim History
# ---------------------------------------------------------------------------
# This module provides a simple in-memory claim history backed by Streamlit
# session state. It is used by the Claim Submission page, Manual Review Queue,
# and Claim History / Audit Trail page.
#
# Streamlit session state persists across reruns and across multi-page apps,
# so it is a convenient beginner-friendly "database" for this demo.
# ---------------------------------------------------------------------------

import datetime
from typing import Any, Dict, List, Optional

import streamlit as st


# ---------------------------------------------------------------------------
# Session State Helpers
# ---------------------------------------------------------------------------

def initialize_history() -> None:
    """
    Ensure the shared claim history list exists in Streamlit session state.
    Safe to call from any page.
    """
    if "claim_history" not in st.session_state:
        st.session_state["claim_history"] = []


def get_history() -> List[Dict[str, Any]]:
    """
    Return a shallow copy of the claim history list.
    """
    initialize_history()
    return list(st.session_state["claim_history"])


def get_manual_review_queue() -> List[Dict[str, Any]]:
    """
    Return claims that are currently in MANUAL_REVIEW status.
    These are claims routed to the Human Review Node.
    """
    return [
        claim
        for claim in get_history()
        if claim.get("final_decision") == "MANUAL_REVIEW"
    ]


def get_claim_by_id(claim_id: str) -> Optional[Dict[str, Any]]:
    """
    Return a single claim from history by its claim_id, or None.
    """
    for claim in get_history():
        if claim.get("claim_id") == claim_id:
            return dict(claim)
    return None


def add_or_update_claim(state: Dict[str, Any]) -> None:
    """
    Add a new claim to history or update an existing claim with the same
    claim_id. A timestamp is recorded every time the claim is saved so the
    audit trail reflects the latest state.
    """
    initialize_history()

    entry = dict(state)
    entry["timestamp"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    history = st.session_state["claim_history"]
    for index, existing in enumerate(history):
        if existing.get("claim_id") == entry.get("claim_id"):
            history[index] = entry
            return

    history.append(entry)
