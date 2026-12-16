from typing import Any

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

from agents.importance_agent import (
    check_email_importance
)
from agents.summary_agent import (
    generate_email_analysis
)


class EmailWorkflowState(TypedDict, total=False):
    email: dict[str, Any]
    importance: dict[str, Any]
    is_important: bool
    summary: str
    urgency: str
    draft_reply: str
    status: str
    error: str


def importance_node(state):
    result = check_email_importance(
        state["email"]
    )

    return {
        "importance": result,
        "is_important": result["is_important"]
    }


def route_by_importance(state):
    if state.get("is_important"):
        return "important"

    return "not_important"


def analysis_node(state):
    try:
        analysis = generate_email_analysis(
            state["email"]
        )

        return {
            "summary": analysis["summary"],
            "urgency": analysis["urgency"],
            "draft_reply": analysis["draft_reply"],
            "status": "PENDING_APPROVAL"
        }

    except Exception as error:
        return {
            "status": "FAILED",
            "error": str(error)
        }


def ignored_node(state):
    return {
        "status": "IGNORED"
    }


workflow_builder = StateGraph(
    EmailWorkflowState
)

workflow_builder.add_node(
    "check_importance",
    importance_node
)

workflow_builder.add_node(
    "analyse_email",
    analysis_node
)

workflow_builder.add_node(
    "ignore_email",
    ignored_node
)

workflow_builder.add_edge(
    START,
    "check_importance"
)

workflow_builder.add_conditional_edges(
    "check_importance",
    route_by_importance,
    {
        "important": "analyse_email",
        "not_important": "ignore_email"
    }
)

workflow_builder.add_edge(
    "analyse_email",
    END
)

workflow_builder.add_edge(
    "ignore_email",
    END
)

email_workflow = workflow_builder.compile()


def process_email(email_data):
    return email_workflow.invoke({
        "email": email_data
    })