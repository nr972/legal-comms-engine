"""Create .docx template files with Jinja2 placeholders for docxtpl."""

from pathlib import Path

from docxtpl import DocxTemplate
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def add_heading(doc: Document, text: str) -> None:
    h = doc.add_heading(text, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_field(doc: Document, label: str, placeholder: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run(f"{label}: ")
    run.bold = True
    p.add_run(placeholder)


def add_body(doc: Document, text: str) -> None:
    doc.add_paragraph(text)



def create_breach_cure_notice():
    doc = Document()
    add_heading(doc, "NOTICE OF BREACH AND OPPORTUNITY TO CURE")
    doc.add_paragraph()
    add_field(doc, "To", "{{counterparty}}")
    add_field(doc, "Date", "{{date}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "This letter serves as formal notice that you are in breach of your contractual "
        "obligations as described below."
    )
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Description of Breach:")
    run.bold = True
    doc.add_paragraph("{{breach_description}}")
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Cure Period:")
    run.bold = True
    doc.add_paragraph(
        "You are hereby given {{cure_period}} from the date of this notice to cure "
        "the above-described breach."
    )
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Required Remediation Steps:")
    run.bold = True
    doc.add_paragraph("{% for step in remediation_steps %}")
    doc.add_paragraph("- {{step}}")
    doc.add_paragraph("{% endfor %}")
    doc.add_paragraph()
    doc.add_paragraph(
        "Failure to cure the breach within the specified period may result in further "
        "action, including but not limited to termination of the agreement and pursuit "
        "of all available legal remedies."
    )
    doc.add_paragraph()
    doc.add_paragraph("Sincerely,")
    doc.add_paragraph("{{author}}")
    doc.save(str(TEMPLATES_DIR / "breach_cure_notice.docx"))


def create_privacy_incident_notification():
    doc = Document()
    add_heading(doc, "PRIVACY INCIDENT NOTIFICATION")
    doc.add_paragraph()
    add_field(doc, "Date", "{{date}}")
    add_field(doc, "Jurisdiction", "{{jurisdiction}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "We are writing to inform you of a privacy incident that may have affected "
        "your personal information."
    )
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Affected Individuals: ")
    run.bold = True
    p.add_run("{{affected_individuals_count}}")
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Types of Data Involved:")
    run.bold = True
    doc.add_paragraph("{% for dtype in data_types %}")
    doc.add_paragraph("- {{dtype}}")
    doc.add_paragraph("{% endfor %}")
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Timeline of Incident:")
    run.bold = True
    doc.add_paragraph("{{timeline}}")
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Remediation Steps Taken:")
    run.bold = True
    doc.add_paragraph("{% for step in remediation_steps %}")
    doc.add_paragraph("- {{step}}")
    doc.add_paragraph("{% endfor %}")
    doc.add_paragraph()
    doc.add_paragraph(
        "We take the protection of your personal information seriously and are "
        "committed to preventing future incidents."
    )
    doc.add_paragraph()
    doc.add_paragraph("Sincerely,")
    doc.add_paragraph("{{author}}")
    doc.save(str(TEMPLATES_DIR / "privacy_incident_notification.docx"))


def create_contract_award_rejection():
    doc = Document()
    add_heading(doc, "CONTRACT {{decision|upper}} LETTER")
    doc.add_paragraph()
    add_field(doc, "To", "{{counterparty}}")
    add_field(doc, "Date", "{{date}}")
    add_field(doc, "Contract Type", "{{contract_type}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "{% if decision == 'award' %}"
        "We are pleased to inform you that your proposal has been selected for the "
        "{{contract_type}} engagement."
        "{% else %}"
        "Thank you for your proposal for the {{contract_type}} engagement. After "
        "careful review, we have decided not to proceed with your proposal at this time."
        "{% endif %}"
    )
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Decision Rationale:")
    run.bold = True
    doc.add_paragraph("{{decision_rationale}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "{% if decision == 'award' %}"
        "We look forward to working with you. A member of our team will be in touch "
        "shortly to discuss next steps."
        "{% else %}"
        "We appreciate your interest and encourage you to respond to future opportunities."
        "{% endif %}"
    )
    doc.add_paragraph()
    doc.add_paragraph("Sincerely,")
    doc.add_paragraph("{{author}}")
    doc.save(str(TEMPLATES_DIR / "contract_award_rejection.docx"))


def create_vendor_termination():
    doc = Document()
    add_heading(doc, "VENDOR TERMINATION NOTICE")
    doc.add_paragraph()
    add_field(doc, "To", "{{vendor_name}}")
    add_field(doc, "Date", "{{date}}")
    add_field(doc, "Contract Reference", "{{contract_reference}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "This letter serves as formal notice of termination of the agreement "
        "referenced above."
    )
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Reason for Termination:")
    run.bold = True
    doc.add_paragraph("{{termination_reason}}")
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Effective Date: ")
    run.bold = True
    p.add_run("{{effective_date}}")
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Transition Requirements:")
    run.bold = True
    doc.add_paragraph("{{transition_requirements}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "Please ensure all transition activities are completed by the effective date. "
        "We reserve all rights and remedies under the agreement."
    )
    doc.add_paragraph()
    doc.add_paragraph("Sincerely,")
    doc.add_paragraph("{{author}}")
    doc.save(str(TEMPLATES_DIR / "vendor_termination.docx"))


def create_legal_hold_notice():
    doc = Document()
    add_heading(doc, "LEGAL HOLD NOTICE")
    doc.add_paragraph()
    add_field(doc, "Date", "{{date}}")
    add_field(doc, "Matter", "{{matter_name}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "IMPORTANT: This is a legal hold notice. You are required to preserve all "
        "documents and electronically stored information (ESI) related to the matter "
        "described below."
    )
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Scope of Hold:")
    run.bold = True
    doc.add_paragraph("{{scope}}")
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Custodian Instructions:")
    run.bold = True
    doc.add_paragraph("{{custodian_instructions}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "Do NOT delete, destroy, modify, or otherwise alter any documents or ESI "
        "that may be relevant to this matter. This includes but is not limited to "
        "emails, documents, chat messages, voicemails, and any other electronic records."
    )
    doc.add_paragraph()
    doc.add_paragraph(
        "If you have any questions about this hold, please contact the legal department "
        "immediately."
    )
    doc.add_paragraph()
    doc.add_paragraph("{{author}}")
    doc.add_paragraph("Legal Department")
    doc.save(str(TEMPLATES_DIR / "legal_hold_notice.docx"))


def create_regulatory_inquiry_response():
    doc = Document()
    add_heading(doc, "RESPONSE TO REGULATORY INQUIRY")
    doc.add_paragraph()
    add_field(doc, "To", "{{authority}}")
    add_field(doc, "Date", "{{date}}")
    add_field(doc, "Reference", "{{inquiry_reference}}")
    add_field(doc, "Response Deadline", "{{response_deadline}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "Dear {{authority}},"
    )
    doc.add_paragraph()
    doc.add_paragraph(
        "We are writing in response to your inquiry referenced above regarding "
        "the following subject matter:"
    )
    doc.add_paragraph()
    doc.add_paragraph("{{subject_matter}}")
    doc.add_paragraph()
    doc.add_paragraph(
        "We take our regulatory obligations seriously and are committed to full "
        "cooperation. Please find our response below."
    )
    doc.add_paragraph()
    doc.add_paragraph("[Response content to be added]")
    doc.add_paragraph()
    doc.add_paragraph(
        "Please do not hesitate to contact us if you require any additional "
        "information or clarification."
    )
    doc.add_paragraph()
    doc.add_paragraph("Respectfully,")
    doc.add_paragraph("{{author}}")
    doc.save(str(TEMPLATES_DIR / "regulatory_inquiry_response.docx"))


def create_board_executive_update():
    doc = Document()
    add_heading(doc, "LEGAL DEPARTMENT UPDATE")
    doc.add_paragraph()
    add_field(doc, "Reporting Period", "{{reporting_period}}")
    add_field(doc, "Date", "{{date}}")
    add_field(doc, "Prepared By", "{{author}}")
    doc.add_paragraph()
    doc.add_paragraph("=" * 60)
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("KEY MATTERS")
    run.bold = True
    doc.add_paragraph("{% for matter in key_matters %}")
    doc.add_paragraph("- {{matter}}")
    doc.add_paragraph("{% endfor %}")
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("RISK ITEMS")
    run.bold = True
    doc.add_paragraph("{% for item in risk_items %}")
    doc.add_paragraph("- {{item}}")
    doc.add_paragraph("{% endfor %}")
    doc.add_paragraph()
    doc.add_paragraph("=" * 60)
    doc.add_paragraph()
    doc.add_paragraph("This update is privileged and confidential. Distribution is "
                      "limited to board members and executive leadership.")
    doc.save(str(TEMPLATES_DIR / "board_executive_update.docx"))


def main():
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Creating templates in {TEMPLATES_DIR}")

    create_breach_cure_notice()
    print("  - breach_cure_notice.docx")

    create_privacy_incident_notification()
    print("  - privacy_incident_notification.docx")

    create_contract_award_rejection()
    print("  - contract_award_rejection.docx")

    create_vendor_termination()
    print("  - vendor_termination.docx")

    create_legal_hold_notice()
    print("  - legal_hold_notice.docx")

    create_regulatory_inquiry_response()
    print("  - regulatory_inquiry_response.docx")

    create_board_executive_update()
    print("  - board_executive_update.docx")

    print("Done! All 7 templates created.")


if __name__ == "__main__":
    main()
