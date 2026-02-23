from datetime import date

import pytest
from pydantic import BaseModel, ValidationError

from api.schemas.communication_types import (
    COMMUNICATION_TYPE_REGISTRY,
    BoardExecutiveUpdateFields,
    BreachCureFields,
    CommunicationType,
    ContractAwardRejectionFields,
    LegalHoldFields,
    PrivacyIncidentFields,
    RegulatoryInquiryFields,
    VendorTerminationFields,
)


class TestBreachCureFields:
    def test_valid(self):
        fields = BreachCureFields(
            counterparty="Acme Corp",
            breach_description="Failure to deliver under Section 4.2",
            cure_period="30 days",
            remediation_steps=["Deliver outstanding items", "Provide status report"],
        )
        assert fields.counterparty == "Acme Corp"
        assert len(fields.remediation_steps) == 2

    def test_missing_required_field(self):
        with pytest.raises(ValidationError):
            BreachCureFields(
                counterparty="Acme Corp",
                breach_description="Failure to deliver",
                cure_period="30 days",
                # missing remediation_steps
            )

    def test_empty_counterparty(self):
        with pytest.raises(ValidationError):
            BreachCureFields(
                counterparty="",
                breach_description="Failure to deliver",
                cure_period="30 days",
                remediation_steps=["Fix it"],
            )

    def test_empty_remediation_steps(self):
        with pytest.raises(ValidationError):
            BreachCureFields(
                counterparty="Acme Corp",
                breach_description="Failure to deliver",
                cure_period="30 days",
                remediation_steps=[],
            )


class TestPrivacyIncidentFields:
    def test_valid(self):
        fields = PrivacyIncidentFields(
            affected_individuals_count=1500,
            data_types=["email addresses", "SSN"],
            jurisdiction="California",
            timeline="Discovered Jan 15, breach occurred Jan 10-12",
            remediation_steps=["Notify affected individuals", "Reset credentials"],
        )
        assert fields.affected_individuals_count == 1500

    def test_negative_count(self):
        with pytest.raises(ValidationError):
            PrivacyIncidentFields(
                affected_individuals_count=-1,
                data_types=["email"],
                jurisdiction="California",
                timeline="Jan 15",
                remediation_steps=["Notify"],
            )

    def test_zero_count_valid(self):
        fields = PrivacyIncidentFields(
            affected_individuals_count=0,
            data_types=["email"],
            jurisdiction="California",
            timeline="Jan 15",
            remediation_steps=["Notify"],
        )
        assert fields.affected_individuals_count == 0


class TestContractAwardRejectionFields:
    def test_valid_award(self):
        fields = ContractAwardRejectionFields(
            counterparty="Vendor Inc",
            contract_type="SaaS Agreement",
            decision="award",
            decision_rationale="Best technical and price proposal",
        )
        assert fields.decision == "award"

    def test_valid_reject(self):
        fields = ContractAwardRejectionFields(
            counterparty="Vendor Inc",
            contract_type="SaaS Agreement",
            decision="reject",
            decision_rationale="Did not meet minimum requirements",
        )
        assert fields.decision == "reject"

    def test_invalid_decision(self):
        with pytest.raises(ValidationError):
            ContractAwardRejectionFields(
                counterparty="Vendor Inc",
                contract_type="SaaS Agreement",
                decision="maybe",
                decision_rationale="Unclear",
            )


class TestVendorTerminationFields:
    def test_valid(self):
        fields = VendorTerminationFields(
            vendor_name="BadVendor LLC",
            contract_reference="MSA-2024-001",
            termination_reason="Repeated SLA violations",
            effective_date=date(2026, 3, 31),
            transition_requirements="Complete data migration by effective date",
        )
        assert fields.effective_date == date(2026, 3, 31)

    def test_date_from_string(self):
        fields = VendorTerminationFields(
            vendor_name="BadVendor LLC",
            contract_reference="MSA-2024-001",
            termination_reason="SLA violations",
            effective_date="2026-03-31",
            transition_requirements="Migrate data",
        )
        assert fields.effective_date == date(2026, 3, 31)


class TestLegalHoldFields:
    def test_valid(self):
        fields = LegalHoldFields(
            matter_name="Smith v. Company",
            scope="All communications with Smith from Jan 2025 to present",
            custodian_instructions="Do not delete any emails, documents, or chat messages",
        )
        assert fields.matter_name == "Smith v. Company"


class TestRegulatoryInquiryFields:
    def test_valid(self):
        fields = RegulatoryInquiryFields(
            authority="SEC",
            inquiry_reference="INQ-2026-0042",
            response_deadline=date(2026, 4, 15),
            subject_matter="Q4 2025 financial disclosures",
        )
        assert fields.authority == "SEC"


class TestBoardExecutiveUpdateFields:
    def test_valid(self):
        fields = BoardExecutiveUpdateFields(
            reporting_period="Q1 2026",
            key_matters=["Patent litigation update", "Regulatory compliance review"],
            risk_items=["Potential class action exposure", "GDPR audit findings"],
        )
        assert len(fields.key_matters) == 2
        assert len(fields.risk_items) == 2

    def test_empty_key_matters(self):
        with pytest.raises(ValidationError):
            BoardExecutiveUpdateFields(
                reporting_period="Q1 2026",
                key_matters=[],
                risk_items=["Something"],
            )


class TestRegistry:
    def test_all_types_registered(self):
        assert len(COMMUNICATION_TYPE_REGISTRY) == 7
        for comm_type in CommunicationType:
            assert comm_type in COMMUNICATION_TYPE_REGISTRY

    def test_registry_configs_complete(self):
        for comm_type, config in COMMUNICATION_TYPE_REGISTRY.items():
            assert config.type_key == comm_type
            assert config.display_name
            assert config.description
            assert config.template_filename.endswith(".docx")
            assert issubclass(config.schema_class, BaseModel)

    def test_all_schemas_produce_json_schema(self):
        for config in COMMUNICATION_TYPE_REGISTRY.values():
            schema = config.schema_class.model_json_schema()
            assert "properties" in schema
            assert "required" in schema
