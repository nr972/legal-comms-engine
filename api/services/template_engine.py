import re
from pathlib import Path

from docxtpl import DocxTemplate


def sanitize_template_value(value: str) -> str:
    """Remove Jinja2 template syntax from user-provided values to prevent injection."""
    return re.sub(r"\{[{%#].*?[}%#]\}", "", value)


def sanitize_context(context: dict) -> dict:
    """Recursively sanitize all string values in the template context."""
    sanitized = {}
    for key, value in context.items():
        if isinstance(value, str):
            sanitized[key] = sanitize_template_value(value)
        elif isinstance(value, list):
            sanitized[key] = [
                sanitize_template_value(v) if isinstance(v, str) else v for v in value
            ]
        else:
            sanitized[key] = value
    return sanitized


class TemplateEngine:
    def render(self, template_path: Path, context: dict, output_path: Path) -> Path:
        """Render a docx template with the given context and save to output_path."""
        safe_context = sanitize_context(context)
        doc = DocxTemplate(str(template_path))
        doc.render(safe_context)
        doc.save(str(output_path))
        return output_path
