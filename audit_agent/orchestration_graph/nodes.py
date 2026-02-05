# The Stateful Orchestrator (LangGraph) - Here we integrate the DSPy module as a node within the LangGraph state machine.
import json
import logging
from typing import Dict, Any, Literal

import dspy

from audit_agent.core.base_node import BaseNode
from audit_agent.core.state import AgentState
from audit_agent.declarative_modules.modules import ComplianceAnalyzer

# Configure module-level logger
logger = logging.getLogger(__name__)


class AnalyzerNode(BaseNode):
    """
    The primary reasoning node.
    Wraps the Neuro-Symbolic DSPy module to analyze documents.
    """

    def __init__(self, dspy_module: dspy.Module = None):
        super().__init__("Analyzer")
        # Allow injection of module for testing, otherwise default to production module
        self.engine = dspy_module if dspy_module else ComplianceAnalyzer()

    def process(self, state: AgentState) -> Dict[str, Any]:
        """
        Executes the DSPy optimization loop for a single document.
        """
        doc = state['input_doc']

        logger.info(f"Analyzer processing Doc ID: {doc.doc_id}")

        # 1. Invoke DSPy Module
        # In a real production scenario, you might load compiled weights here
        # self.engine.load("optimized_compliance_v1.json")
        prediction = self.engine(content=doc.content, doc_type=doc.doc_type.value)

        # 2. Robust Parsing Logic
        # LLMs can sometimes return strings or malformed JSON despite instructions.
        # We implement defensive coding here to prevent graph crashes.

        # Parse Risk Score
        try:
            # Handle cases where model adds text like "Risk: 0.8"
            clean_score = str(prediction.risk_score).strip().replace("Risk:", "")
            risk = float(clean_score)
        except (ValueError, TypeError):
            logger.error(f"Failed to parse risk score: {prediction.risk_score}. Defaulting to 1.0.")
            risk = 1.0  # Fail Safe: Default to high risk on parsing error

        # Parse Extracted Entities
        try:
            # Attempt to parse the JSON string returned by the LLM
            entities = json.loads(prediction.entities)
        except json.JSONDecodeError:
            # Fallback for malformed JSON
            logger.warning(f"JSON Parse Fail for entities: {prediction.entities}")
            entities = {"raw": prediction.entities, "error": "JSON Parse Fail"}

        # 3. Return State Update
        return {
            "extracted_entities": entities,
            "risk_score": risk,
            # DSPy's ChainOfThought provides the 'reasoning' trace
            "analysis_trail": [prediction.reasoning]
        }


class HumanReviewRouter(BaseNode):
    """
    Logic node to determine if human intervention is required.
    Acts as a gatekeeper in the graph.
    """

    def __init__(self, threshold: float = 0.8):
        super().__init__("Router")
        self.threshold = threshold

    def process(self, state: AgentState) -> Dict[str, Any]:
        # This node doesn't update state directly during the 'process' phase,
        # but we implement the interface to be safe.
        return {}

    def route(self, state: AgentState) -> Literal["human_review", "auto_approve"]:
        """
        Conditional logic for the graph edges.
        """
        score = state.get('risk_score', 0.0)

        if score >= self.threshold:
            logger.info(f"Routing to HUMAN REVIEW (Score: {score} >= {self.threshold})")
            return "human_review"

        logger.info(f"Routing to AUTO APPROVE (Score: {score} < {self.threshold})")
        return "auto_approve"


# --- Terminal Nodes ---

def human_review_node(state: AgentState) -> Dict[str, Any]:
    """Terminal node for high-risk items."""
    return {
        "final_verdict": "Flagged for Human Review",
        "requires_human_review": True
    }


def auto_approve_node(state: AgentState) -> Dict[str, Any]:
    """Terminal node for low-risk items."""
    return {
        "final_verdict": "Approved",
        "requires_human_review": False
    }
