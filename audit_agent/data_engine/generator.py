# Synthetic Data Engine - For demo purposes, generate synthetic data using Faker
import random
import uuid
from typing import List

from faker import Faker

from audit_agent.data_engine.providers import HealthcareProvider, FinanceProvider
from audit_agent.data_models.schemas import ComplianceDocument, DocumentType, ComplianceLabel


class SyntheticDataEngine:
    def __init__(self, seed: int = 42):
        self.fake = Faker()
        self.fake.add_provider(HealthcareProvider)
        self.fake.add_provider(FinanceProvider)
        Faker.seed(seed)
        random.seed(seed)

    def generate_healthcare_dataset(self, num_records: int = 10) -> List[ComplianceDocument]:
        dataset = []
        for _ in range(num_records):
            patient = self.fake.name()
            ssn = self.fake.ssn()

            # 30% chance of generating a violation for testing recall [cite: 139]
            is_violation = random.random() < 0.3

            if is_violation:
                content = self.fake.hipaa_violation_email(patient, ssn)
                labels = [ComplianceLabel.PII_EXPOSURE, ComplianceLabel.UNENCRYPTED_TRANSMISSION]
            else:
                content = self.fake.medical_note(patient)
                labels = [ComplianceLabel.CLEAN]

            dataset.append(ComplianceDocument(
                doc_type=DocumentType.HIPAA_AUDIT,
                content=content,
                metadata={"patient_id": str(uuid.uuid4()), "department": "Internal Medicine"},
                ground_truth_labels=labels
            ))
        return dataset

    def generate_finance_dataset(self, num_records: int = 10) -> List[ComplianceDocument]:
        dataset = []
        for _ in range(num_records):
            entity = self.fake.company()

            # Generate amounts biased towards the $10k structuring threshold [cite: 155]
            if random.random() < 0.2:
                amount = random.uniform(9000, 9999)  # Suspicious range
            else:
                amount = random.uniform(100, 15000)  # Normal range

            content = self.fake.aml_transaction_narrative(entity, amount)
            labels = []

            if 9000 < amount < 10000:
                labels.append(ComplianceLabel.POSSIBLE_STRUCTURING)
            elif amount > 50000:
                labels.append(ComplianceLabel.LAYERED_TRANSACTION)
            else:
                labels.append(ComplianceLabel.CLEAN)

            dataset.append(ComplianceDocument(
                doc_type=DocumentType.AML_REVIEW,
                content=content,
                metadata={"amount": amount, "entity": entity, "currency": "USD"},
                ground_truth_labels=labels
            ))
        return dataset
