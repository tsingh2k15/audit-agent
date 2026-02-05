# The Stateful Orchestrator (LangGraph) - Here we integrate the DSPy module as a node within the LangGraph state machine.
from langgraph.graph import StateGraph, END

from audit_agent.core.base_node import BaseNode
from audit_agent.core.state import AgentState
from audit_agent.declarative_modules.modules import ComplianceAnalyzer


# Define the Node
class AnalyzerNode(BaseNode):
    def __init__(self):
        super().__init__("Analyzer")
        self.engine = ComplianceAnalyzer()

    def process(self, state: AgentState) -> dict:
        doc = state['input_doc']
        pred = self.engine(content=doc.content, doc_type=doc.doc_type.value)

        # Simple parsing for demo purposes
        try:
            risk = float(pred.risk_score)
        except:
            risk = 1.0  # Fail Safe

        return {
            "risk_score": risk,
            "analysis_trail": [pred.reasoning],
            "extracted_entities": pred.entities,
            "requires_human_review": pred.requires_human_review,
            "final_verdict": pred.final_verdict
        }


# Define the Graph
def build_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("analyzer", AnalyzerNode())

    # Simple routing logic
    def route(state):
        return "human_review" if state['risk_score'] > 0.7 else "auto_approve"

    workflow.set_entry_point("analyzer")
    workflow.add_conditional_edges(
        "analyzer", route,
        {"human_review": END, "auto_approve": END}
    )
    return workflow.compile()
