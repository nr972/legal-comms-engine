from pydantic import ValidationError
from sqlalchemy.orm import Session

from api.models.communication import CommunicationLog
from api.schemas.communication_types import (
    COMMUNICATION_TYPE_REGISTRY,
    CommunicationType,
)
from api.services.file_service import FileService
from api.services.template_engine import TemplateEngine


class GenerationError(Exception):
    pass


class Generator:
    def __init__(self, file_service: FileService, template_engine: TemplateEngine) -> None:
        self.file_service = file_service
        self.template_engine = template_engine

    def generate(
        self,
        communication_type: CommunicationType,
        fields: dict,
        author: str,
        recipient: str | None,
        db: Session,
        claude_enhanced: bool = False,
    ) -> CommunicationLog:
        """Validate fields, render template, save output, and create a log entry."""
        config = COMMUNICATION_TYPE_REGISTRY.get(communication_type)
        if not config:
            raise GenerationError(f"Unknown communication type: {communication_type}")

        # Validate fields against the schema
        try:
            validated = config.schema_class(**fields)
        except ValidationError as e:
            raise GenerationError(f"Field validation failed: {e}") from e

        # Auto-detect recipient from fields if not provided
        if not recipient and config.default_recipient_field:
            recipient = getattr(validated, config.default_recipient_field, None)

        # Resolve template path
        template_path = self.file_service.get_template_path(config.template_filename)

        # Create output path
        output_path, relative_filename = self.file_service.create_output_path(
            communication_type.value
        )

        # Build template context — convert validated model to dict, serializing dates as strings
        context = validated.model_dump()
        for key, value in context.items():
            if hasattr(value, "isoformat"):
                context[key] = value.isoformat()

        # Render the template
        self.template_engine.render(template_path, context, output_path)

        # Build summary (no PII — just type and recipient name)
        summary_parts = [config.display_name]
        if recipient:
            summary_parts.append(f"to {recipient}")
        summary = " ".join(summary_parts)

        # Create log entry
        log_entry = CommunicationLog(
            communication_type=communication_type.value,
            recipient=recipient,
            author=author,
            filename=relative_filename,
            summary=summary,
            claude_enhanced=claude_enhanced,
        )
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)

        return log_entry
