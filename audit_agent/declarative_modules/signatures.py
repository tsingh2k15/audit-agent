# The Cognitive Kernel
# Define declarative self improving modules and signatures, instead of hard coding brittle prompts which could become maintenance nightmare at scale.
import dspy


class EntityExtractionSignature(dspy.Signature):
    """Extract compliance-relevant entities (PII, Amounts) from text."""
    content: str = dspy.InputField(desc="The raw document text")
    doc_type: str = dspy.InputField(desc="Type of document (HIPAA or AML)")
    entities: str = dspy.OutputField(desc="JSON string of extracted entities")


class RiskAssessmentSignature(dspy.Signature):
    """Assess risk based on extracted entities and context."""
    content: str = dspy.InputField()
    entities: str = dspy.InputField()
    risk_score: float = dspy.OutputField(desc="Score 0.0 (Safe) to 1.0 (Critical)")
    reasoning: str = dspy.OutputField(desc="Chain of thought explanation")
    requires_human_review: bool = dspy.OutputField(
        desc="Boolean flag triggering human review if risk is high - (True) or (False)")
    final_verdict: str = dspy.OutputField(desc="Resulting verdict - (Approved) or (Flagged)")
