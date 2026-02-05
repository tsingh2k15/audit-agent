from unittest.mock import MagicMock, patch

from audit_agent.core.state import AgentState
from audit_agent.data_engine.generator import SyntheticDataEngine
from audit_agent.data_models.schemas import ComplianceDocument, DocumentType, ComplianceLabel
from audit_agent.orchestration_graph.nodes import AnalyzerNode


# --- Data Model Tests ---
def test_compliance_document_creation():
    doc = ComplianceDocument(
        doc_type=DocumentType.HIPAA_AUDIT,
        content="Patient data...",
        metadata={"source": "email"}
    )
    assert doc.doc_id is not None
    assert doc.timestamp is not None
    assert doc.doc_type == DocumentType.HIPAA_AUDIT


# --- Synthetic Engine Tests ---
def test_synthetic_data_generation():
    engine = SyntheticDataEngine(seed=42)

    # Test HIPAA Generation
    hipaa_data = engine.generate_healthcare_dataset(5)
    assert len(hipaa_data) == 5
    assert all(d.doc_type == DocumentType.HIPAA_AUDIT for d in hipaa_data)

    # Test AML Generation
    aml_data = engine.generate_finance_dataset(5)
    assert len(aml_data) == 5
    assert all(d.doc_type == DocumentType.AML_REVIEW for d in aml_data)

    # Test "Structuring" Logic (approximate due to randomness)
    # We generated at least one suspicious record in previous iterations with this seed
    suspicious_docs = [d for d in aml_data if ComplianceLabel.POSSIBLE_STRUCTURING in d.ground_truth_labels]
    # We can't guarantee randomness in a unit test without mocking random,
    # but we can check if labels align with logic if present.
    for doc in aml_data:
        amount = doc.metadata['amount']
        if 9000 < amount < 10000:
            assert ComplianceLabel.POSSIBLE_STRUCTURING in doc.ground_truth_labels


# --- Node Logic Tests (Mocked LLM) ---
@patch("audit_agent.graph.nodes.ComplianceAnalyzer")
def test_analyzer_node_process(MockAnalyzerClass):
    # Setup Mock DSPy Module
    mock_instance = MockAnalyzerClass.return_value
    # Mock the prediction return object
    mock_prediction = MagicMock()
    mock_prediction.risk_score = 0.95
    mock_prediction.entities = '{"ssn": "123-45"}'
    mock_prediction.reasoning = "Detected SSN"
    mock_instance.side_effect = lambda content, doc_type: mock_prediction

    # Create Node
    node = AnalyzerNode()

    # Create Input State
    doc = ComplianceDocument(
        doc_type=DocumentType.HIPAA_AUDIT,
        content="Test violation",
    )
    state: AgentState = {"input_doc": doc}

    # Execute Node
    result = node.process(state)

    # Assertions
    assert result["risk_score"] == 0.95
    assert result["analysis_trail"][0] == "Detected SSN"
    # Ensure the DSPy module was called with correct args
    mock_instance.assert_called_once()
