from dataclasses import dataclass
from datetime import date
from enum import Enum

from pydantic import BaseModel, Field


class CommunicationType(str, Enum):
    BREACH_CURE = "breach_cure_notice"
    PRIVACY_INCIDENT = "privacy_incident_notification"
    CONTRACT_AWARD_REJECTION = "contract_award_rejection"
    VENDOR_TERMINATION = "vendor_termination"
    LEGAL_HOLD = "legal_hold_notice"
    REGULATORY_INQUIRY = "regulatory_inquiry_response"
    BOARD_EXECUTIVE_UPDATE = "board_executive_update"


# --- Pydantic schemas for each communication type ---


class BreachCureFields(BaseModel):
    counterparty: str = Field(..., min_length=1, description="Name of the counterparty in breach")
    breach_description: str = Field(
        ..., min_length=1, description="Description of the breach"
    )
    cure_period: str = Field(
        ..., min_length=1, description="Time period allowed to cure (e.g., '30 days')"
    )
    remediation_steps: list[str] = Field(
        ..., min_length=1, description="Required remediation steps"
    )


class PrivacyIncidentFields(BaseModel):
    affected_individuals_count: int = Field(
        ..., ge=0, description="Number of affected individuals"
    )
    data_types: list[str] = Field(..., min_length=1, description="Types of data involved")
    jurisdiction: str = Field(..., min_length=1, description="Applicable jurisdiction")
    timeline: str = Field(..., min_length=1, description="Timeline of the incident")
    remediation_steps: list[str] = Field(
        ..., min_length=1, description="Steps taken or planned"
    )


class ContractAwardRejectionFields(BaseModel):
    counterparty: str = Field(..., min_length=1, description="Name of the counterparty")
    contract_type: str = Field(..., min_length=1, description="Type of contract")
    decision: str = Field(
        ..., pattern=r"^(award|reject)$", description="Decision: 'award' or 'reject'"
    )
    decision_rationale: str = Field(
        ..., min_length=1, description="Rationale for the decision"
    )


class VendorTerminationFields(BaseModel):
    vendor_name: str = Field(..., min_length=1, description="Name of the vendor")
    contract_reference: str = Field(
        ..., min_length=1, description="Contract identifier/reference"
    )
    termination_reason: str = Field(..., min_length=1, description="Reason for termination")
    effective_date: date = Field(..., description="Effective date of termination")
    transition_requirements: str = Field(
        ..., min_length=1, description="Transition requirements"
    )


class LegalHoldFields(BaseModel):
    matter_name: str = Field(..., min_length=1, description="Name of the legal matter")
    scope: str = Field(..., min_length=1, description="Scope of the hold")
    custodian_instructions: str = Field(
        ..., min_length=1, description="Instructions for custodians"
    )


class RegulatoryInquiryFields(BaseModel):
    authority: str = Field(..., min_length=1, description="Regulatory authority name")
    inquiry_reference: str = Field(
        ..., min_length=1, description="Inquiry reference number"
    )
    response_deadline: date = Field(..., description="Deadline for response")
    subject_matter: str = Field(
        ..., min_length=1, description="Subject matter of the inquiry"
    )


class BoardExecutiveUpdateFields(BaseModel):
    reporting_period: str = Field(
        ..., min_length=1, description="Period covered by the update (e.g., 'Q1 2026')"
    )
    key_matters: list[str] = Field(
        ..., min_length=1, description="Key legal matters to report"
    )
    risk_items: list[str] = Field(..., min_length=1, description="Risk items to highlight")


# --- Registry ---


@dataclass(frozen=True)
class CommunicationTypeConfig:
    """Configuration for a single communication type."""

    type_key: CommunicationType
    display_name: str
    description: str
    schema_class: type[BaseModel]
    template_filename: str
    default_recipient_field: str | None = None


COMMUNICATION_TYPE_REGISTRY: dict[CommunicationType, CommunicationTypeConfig] = {
    CommunicationType.BREACH_CURE: CommunicationTypeConfig(
        type_key=CommunicationType.BREACH_CURE,
        display_name="Breach/Cure Notice",
        description="Notice of breach with cure period and remediation requirements",
        schema_class=BreachCureFields,
        template_filename="breach_cure_notice.docx",
        default_recipient_field="counterparty",
    ),
    CommunicationType.PRIVACY_INCIDENT: CommunicationTypeConfig(
        type_key=CommunicationType.PRIVACY_INCIDENT,
        display_name="Privacy Incident Notification",
        description="Notification of a privacy/data incident to affected parties",
        schema_class=PrivacyIncidentFields,
        template_filename="privacy_incident_notification.docx",
    ),
    CommunicationType.CONTRACT_AWARD_REJECTION: CommunicationTypeConfig(
        type_key=CommunicationType.CONTRACT_AWARD_REJECTION,
        display_name="Contract Award/Rejection Letter",
        description="Letter communicating a contract award or rejection decision",
        schema_class=ContractAwardRejectionFields,
        template_filename="contract_award_rejection.docx",
        default_recipient_field="counterparty",
    ),
    CommunicationType.VENDOR_TERMINATION: CommunicationTypeConfig(
        type_key=CommunicationType.VENDOR_TERMINATION,
        display_name="Vendor Termination Letter",
        description="Letter notifying a vendor of contract termination",
        schema_class=VendorTerminationFields,
        template_filename="vendor_termination.docx",
        default_recipient_field="vendor_name",
    ),
    CommunicationType.LEGAL_HOLD: CommunicationTypeConfig(
        type_key=CommunicationType.LEGAL_HOLD,
        display_name="Legal Hold Notice",
        description="Notice to preserve documents and data for pending or anticipated litigation",
        schema_class=LegalHoldFields,
        template_filename="legal_hold_notice.docx",
    ),
    CommunicationType.REGULATORY_INQUIRY: CommunicationTypeConfig(
        type_key=CommunicationType.REGULATORY_INQUIRY,
        display_name="Regulatory Inquiry Response",
        description="Response to an inquiry from a regulatory authority",
        schema_class=RegulatoryInquiryFields,
        template_filename="regulatory_inquiry_response.docx",
        default_recipient_field="authority",
    ),
    CommunicationType.BOARD_EXECUTIVE_UPDATE: CommunicationTypeConfig(
        type_key=CommunicationType.BOARD_EXECUTIVE_UPDATE,
        display_name="Board/Executive Legal Update",
        description="Legal status update for board members or executive leadership",
        schema_class=BoardExecutiveUpdateFields,
        template_filename="board_executive_update.docx",
    ),
}
