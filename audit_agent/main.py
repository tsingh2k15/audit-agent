import logging
import pprint

from audit_agent.data_engine.generator import SyntheticDataEngine
from audit_agent.orchestration_graph.workflow import build_graph

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def run_demo():
    logger.info("Initializing audit_agent...")

    # 1. Initialize Synthetic Data Engine
    logger.info("Generating Synthetic Ground Truth Data...")
    engine = SyntheticDataEngine(seed=201)

    # Generate a mix of HIPAA(healthcare domain) and AML(finance domain) records
    hipaa_docs = engine.generate_healthcare_dataset(num_records=3)
    aml_docs = engine.generate_finance_dataset(num_records=3)
    all_docs = hipaa_docs + aml_docs

    logger.info(f"Generated {len(all_docs)} documents for audit.")

    # 2. Build the LangGraph Application
    app = build_graph()

    # 3. Execution Loop
    logger.info("Starting Audit Batch Processing...\n")

    results = []

    for doc in all_docs:
        logger.info(f"--- Processing Doc ID: {doc.doc_id} ({doc.doc_type.value}) ---")

        # Initialize Graph State
        initial_state = {
            "input_doc": doc,
            "messages": [],
            "analysis_trail": [],
            "risk_score": 0.0,
            "extracted_entities": {},
            "requires_human_review": False,
            "final_verdict": None
        }

        # Invoke the Graph
        # Note: In a real production grade app, use .stream() for async events
        final_state = app.invoke(initial_state)

        # Extract Results

        results.append({
            "id": doc.doc_id,
            "type": doc.doc_type,
            "content": doc.content,
            "metadata": doc.metadata,
            "ground_truth": doc.ground_truth_labels,
            "extracted_entities": final_state.get("extracted_entities", {}),
            "risk_score": final_state.get("risk_score", 0.0),
            "reasoning": final_state.get('analysis_trail', []),
            "requires_human_review": final_state.get("requires_human_review", False),
            "final_verdict": final_state.get("final_verdict", "Unknown"),
        })

    # 4. Summary
    logger.info("--- Batch Audit Summary ---")

    for result in results:
        pretty_data = pprint.pformat(result, indent=4)
        logger.info(pretty_data)

    logger.info(f"Total Processed: {len(results)}")


if __name__ == "__main__":
    run_demo()
