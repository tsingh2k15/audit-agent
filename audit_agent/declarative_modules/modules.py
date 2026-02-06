# The Cognitive Kernel
# Define declarative self improving modules and signatures, instead of hard coding brittle prompts which could become maintenance nightmare at scale.
import os

import dspy

from audit_agent.declarative_modules.signatures import EntityExtractionSignature, RiskAssessmentSignature

# Setting up a Gemini model as default language model for demo purposes (this can be made dynamic and configurable)
lm = dspy.LM('gemini/gemini-2.5-flash',
             api_key=os.getenv('GEMINI_API_KEY'))

# Configure globally for demo purposes
dspy.configure(lm=lm)


class ComplianceAnalyzer(dspy.Module):
    def __init__(self):
        super().__init__()
        # ChainOfThought forces the model to verbalize reasoning steps
        self.extractor = dspy.ChainOfThought(EntityExtractionSignature)
        self.assessor = dspy.ChainOfThought(RiskAssessmentSignature)

    def forward(self, content: str, doc_type: str):
        # Step 1: Extract
        extraction = self.extractor(content=content, doc_type=doc_type)
        # Step 2: Assess using extracted data
        assessment = self.assessor(content=content, entities=extraction.entities)

        # uncomment to see the underlying prompt used for debugging purposes
        # dspy.inspect_history(n=1)


        return dspy.Prediction(
            entities=extraction.entities,
            risk_score=assessment.risk_score,
            reasoning=assessment.reasoning,
            requires_human_review=assessment.requires_human_review,
            final_verdict=assessment.final_verdict
        )
