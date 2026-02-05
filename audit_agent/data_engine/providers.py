import random

from faker.providers import BaseProvider


class HealthcareProvider(BaseProvider):
    """Generates synthetic healthcare records simulating HIPAA scenarios."""

    @staticmethod
    def medical_note(patient_name: str) -> str:
        """Generates a standard clinical note (clean data)."""
        templates = [
            f"Patient {patient_name} presented with symptoms of acute bronchitis. Prescribed Amoxicillin 500mg.",
            f"Follow-up visit for {patient_name}. BP 120/80. Patient reports improvement in mobility.",
            f"Routine checkup for {patient_name}. No significant findings. Scheduled for annual review."
        ]
        return random.choice(templates)

    def hipaa_violation_email(self, patient_name: str, ssn: str) -> str:
        """Simulates a common HIPAA violation: Unencrypted email with PHI (SSN)[cite: 103]."""
        return (
            f"Subject: URGENT: Billing Records for {patient_name}\n"
            f"From: dr.smith@medisecure.internal\n"
            f"To: billing@external-vendor.com\n\n"
            f"Hi Team,\n"
            f"We are facing a denial for {patient_name}. The insurer claims the ID is wrong.\n"
            f"For your reference, the patient's full SSN is {ssn} and DOB is {self.generator.date_of_birth()}.\n"
            f"Please correct this in the portal immediately. I have attached the unredacted history.\n\n"
            f"Thanks,\nDr. Smith"
        )


class FinanceProvider(BaseProvider):
    """Generates synthetic financial narratives simulating AML scenarios[cite: 115]."""

    @staticmethod
    def aml_transaction_narrative(entity_name: str, amount: float) -> str:
        # Simulating 'Structuring' (Smurfing): amounts just below the $10k reporting threshold [cite: 118]
        if 9000 < amount < 10000:
            return (
                f"Wire transfer of ${amount:,.2f} from {entity_name} to offshore holding via shell. "
                f"Part of series 4/10 to avoid CTR."
            )

        # Simulating Layering [cite: 121]
        if amount > 50000:
            return (
                f"International transfer of ${amount:,.2f} to {entity_name} (Cayman Islands) "
                f"for 'Consulting Services'. Immediately forwarded to entity in Panama."
            )

        # Standard clean transaction
        return (
            f"Standard payment of ${amount:,.2f} to {entity_name} for monthly server hosting services. "
            f"Invoice #{random.randint(1000, 9999)}."
        )
