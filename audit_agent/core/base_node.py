from abc import ABC, abstractmethod
from typing import Dict, Any

from audit_agent.core.state import AgentState
from audit_agent.observability.tracer import trace_agent_node


class BaseNode(ABC):
    """
    Abstract base class for all workflow nodes.
    Enforces a standard interface for execution and observability.
    """

    def __init__(self, node_name: str):
        self.node_name = node_name

    @abstractmethod
    def process(self, state: AgentState) -> Dict[str, Any]:
        """
        Core logic to be implemented by concrete nodes.
        Must return a dict of state updates.
        """
        pass

    # TODO: uncomment this decorator after connectivity is setup with an observability platform like Datadog
    # @trace_agent_node
    def __call__(self, state: AgentState) -> Dict[str, Any]:
        """
        Callable interface for LangGraph integration.
        Wraps the process method with logging and tracing.
        """
        print(f"--- Executing Node: {self.node_name} ---")

        # Execute the concrete implementation
        result = self.process(state)

        return result
