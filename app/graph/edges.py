
from app.graph.state import AgentState


def choose_review_step(state: AgentState) -> str:
    return (
        "resolve"
        if state.get("mismatches")
        else "validate"
    )


def after_validation(state: AgentState) -> str:
    return (
        "mapping"
        if state.get("is_valid") is True
        else "review"
    )


def after_mapping(state: AgentState) -> str:
    return (
        "confirm"
        if state.get("mapping_completed") is True
        else "end"
    )
