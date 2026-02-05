# The Contract - We use Pydantic to strictly define the universe of valid inputs and outputs. This prevents "schema hallucination."
import uuid
from datetime import datetime
from enum import Enum
from typing import List, Optional, Any, Dict

from pydantic import BaseModel, Field, field_validator


class DomainType(str, Enum):
    HEALTHCARE = "healthcare"
    FINANCE = "finance"


class ViolationSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DocumentType(str, Enum):
    HIPAA_AUDIT = "HIPAA_AUDIT"
    AML_REVIEW = "AML_REVIEW"


class ComplianceLabel(str, Enum):
    CLEAN = "CLEAN"
    PII_EXPOSURE = "PII_EXPOSURE"
    POSSIBLE_STRUCTURING = "POSSIBLE_STRUCTURING"
    UNENCRYPTED_TRANSMISSION = "UNENCRYPTED_TRANSMISSION"
    LAYERED_TRANSACTION = "LAYERED_TRANSACTION"


class ComplianceDocument(BaseModel):
    """Represents a standardized compliance document for ingestion."""
    doc_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    doc_type: DocumentType
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    ground_truth_labels: Optional[List[ComplianceLabel]] = None


class ComplianceFinding(BaseModel):
    """Represents a single detected compliance issue."""
    rule_id: str = Field(..., description="The specific regulation violated (e.g., 'HIPAA-164.312', 'AML-BSA-314a').")
    severity: ViolationSeverity
    evidence: str = Field(..., description="The exact text snippet or data point that triggered the finding.")
    reasoning: str = Field(..., description="Chain-of-thought explanation for why this is a violation.")
    confidence_score: float = Field(..., ge=0.0, le=1.0)


class DocumentAnalysis(BaseModel):
    """The final output of the agent."""
    doc_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    is_compliant: bool
    findings: List[ComplianceFinding]

    @field_validator('is_compliant')
    @classmethod
    def check_consistency(cls, v, info):
        """Self-consistency check: cannot be compliant if critical findings exist."""
        if info.data.get('findings') and any(f.severity == ViolationSeverity.CRITICAL for f in info.data['findings']):
            if v: raise ValueError("Document cannot be compliant with CRITICAL findings.")
        return v
