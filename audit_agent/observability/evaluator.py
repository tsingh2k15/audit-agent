# The Trust Layer - wrapping execution in Datadog traces and spans and tracking custom metrics
# TODO : this feature is not complete, as it will need connectivity setup to an observability platform like Datadog
import logging
import random
from typing import List, Dict, Any

from datasets import Dataset

try:
    from ragas import evaluate
    from ragas.metrics import faithfulness, answer_relevancy

    RAGAS_AVAILABLE = True
except ImportError:
    RAGAS_AVAILABLE = False

# Import Datadog Tracer
try:
    from ddtrace import tracer

    DD_AVAILABLE = True
except ImportError:
    DD_AVAILABLE = False
    tracer = None

logger = logging.getLogger(__name__)


class EvaluationService:
    """
    Service to run cost-efficient evaluations on a sample of production traces.
    Integrates Ragas scores directly into Datadog spans.
    """

    def __init__(self, sample_rate: float = 0.1):
        """
        Args:
            sample_rate: Percentage of traffic to evaluate (0.0 to 1.0).
                         Defaults to 10%[cite: 378].
        """
        self.sample_rate = sample_rate

    def should_evaluate(self) -> bool:
        """Determines if the current trace should be sampled for evaluation."""
        return random.random() < self.sample_rate

    def evaluate_trace(self, question: str, answer: str, contexts: List[str]):
        """
        Runs Ragas evaluation on a specific agent interaction.

        Args:
            question: The input query or document content trigger.
            answer: The agent's final response or reasoning trail.
            contexts: List of retrieved context strings or source text used for analysis.
        """
        if not RAGAS_AVAILABLE:
            logger.warning("Ragas not installed. Skipping evaluation.")
            return

        if not self.should_evaluate():
            return

        logger.info("Running Ragas evaluation on sampled trace...")

        # Ragas expects a HuggingFace Dataset format [cite: 385]
        data = {
            'question': [question],
            'answer': [answer],
            'contexts': [contexts],
            # If ground_truth is available in production (rare), add it here.
            # 'ground_truth': [ground_truth]
        }

        dataset = Dataset.from_dict(data)

        try:
            # Execute Evaluation
            # Uses default model configuration unless specified otherwise in env vars
            results = evaluate(
                dataset=dataset,
                metrics=[faithfulness, answer_relevancy]
            )

            # Emit Metrics to Datadog
            self.emit_metrics_to_datadog(results)

        except Exception as e:
            logger.error(f"Error during Ragas evaluation: {str(e)}")

    @staticmethod
    def emit_metrics_to_datadog(results: Dict[str, Any]):
        """
        Attaches Ragas scores to the active Datadog span.
        """
        if not DD_AVAILABLE or not tracer:
            logger.info(f"Datadog not available. Ragas Results: {results}")
            return

        # Use the current active span or create a new one if this runs async
        current_span = tracer.current_span()

        if current_span:
            # Log metrics for "Quality Drift" monitoring [cite: 368]
            # These keys (ragas.faithfulness) can be used in DD Dashboards
            current_span.set_metric("ragas.faithfulness", results.get('faithfulness', 0.0))
            current_span.set_metric("ragas.answer_relevancy", results.get('answer_relevancy', 0.0))

            logger.info(f"Emitted Ragas Metrics to Datadog: {results}")
        else:
            logger.warning("No active Datadog span found to attach metrics.")
