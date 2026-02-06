import functools
import logging

logger = logging.getLogger(__name__)

# Try importing Datadog, strictly fail-safe for local dev
try:
    from ddtrace import tracer

    DD_AVAILABLE = True
except ImportError:
    DD_AVAILABLE = False
    tracer = None

# TODO : this decorator feature is not complete, as it will need connectivity setup to an observability platform like Datadog
def trace_agent_node(func):
    """
    Decorator to wrap LangGraph nodes with Datadog tracing.
    Captures execution time, errors, and business metrics like 'risk_score'.
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Identify the node name from the class instance (args[0] is self)
        node_name = "unknown_node"
        if args and hasattr(args[0], 'node_name'):
            node_instance = args[0]
            node_name = node_instance.node_name

        if DD_AVAILABLE:
            with tracer.trace(f"agent.node.{node_name}", service="audit-agent", span_type="llm") as span:
                span.set_tag("node.name", node_name)
                try:
                    result = func(*args, **kwargs)

                    # Extract and log business metrics if present in the state update
                    if isinstance(result, dict) and "risk_score" in result:
                        span.set_metric("compliance.risk_score", result["risk_score"])

                    return result
                except Exception as e:
                    span.set_tag("error", True)
                    span.set_tag("error.message", str(e))
                    raise e
        else:
            # Fallback for local dev without Datadog
            logger.debug(f"Tracing Node: {node_name}")
            return func(*args, **kwargs)

    return wrapper
