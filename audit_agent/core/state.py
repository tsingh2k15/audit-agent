import operator
from typing import TypedDict, Annotated, List, Dict, Any, Optional

from langchain_core.messages import BaseMessage

from audit_agent.data_models.schemas import ComplianceDocument


class AgentState(TypedDict):
    """
    The persistent state of the compliance workflow.
    Acts as the memory for the agent, accumulating analysis trails and decisions.
    """

    # The raw input document being audited
    input_doc: ComplianceDocument

    # Chat history (if conversational capabilities are added later)
    # Uses operator.add to append new messages to the list
    messages: Annotated[List[BaseMessage], operator.add]

    # The immutable audit log of the agent's "thoughts" and reasoning steps
    # Appends new logs rather than overwriting
    analysis_trail: Annotated[List[str], operator.add]

    # Structured data extracted from the document (e.g., SSNs, Amounts)
    extracted_entities: Dict[str, Any]

    # Quantitative risk assessment (0.0 to 1.0)
    risk_score: float

    # Boolean flag triggering the human-in-the-loop router
    requires_human_review: bool

    # The final decision string (e.g., "Approved", "Flagged")
    final_verdict: Optional[str]
