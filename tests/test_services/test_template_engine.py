import pytest
from docx import Document as DocxDocument

from api.services.template_engine import TemplateEngine, sanitize_context, sanitize_template_value


class TestSanitizeTemplateValue:
    def test_strips_jinja2_variable(self):
        assert sanitize_template_value("hello {{world}}") == "hello "

    def test_strips_jinja2_block(self):
        assert sanitize_template_value("{% import os %}") == ""

    def test_strips_jinja2_comment(self):
        assert sanitize_template_value("{# comment #}") == ""

    def test_preserves_normal_text(self):
        assert sanitize_template_value("Normal legal text") == "Normal legal text"

    def test_preserves_curly_braces_alone(self):
        assert sanitize_template_value("JSON {key: value}") == "JSON {key: value}"

    def test_strips_nested_injection(self):
        assert sanitize_template_value("{{config.__class__}}") == ""

    def test_strips_import_attack(self):
        result = sanitize_template_value("{% import os %}{{os.system('rm -rf /')}}")
        assert "import" not in result
        assert "os.system" not in result

    def test_preserves_special_chars(self):
        text = 'O\'Brien & Associates, "LLC" (est. 2020)'
        assert sanitize_template_value(text) == text


class TestSanitizeContext:
    def test_sanitizes_strings(self):
        ctx = {"name": "Acme {{Corp}}", "count": 5}
        result = sanitize_context(ctx)
        assert result["name"] == "Acme "
        assert result["count"] == 5

    def test_sanitizes_lists(self):
        ctx = {"steps": ["Step 1", "Step {% raw %}2{% endraw %}"]}
        result = sanitize_context(ctx)
        assert result["steps"][0] == "Step 1"
        assert "raw" not in result["steps"][1]


class TestTemplateEngineRender:
    def test_render_simple_template(self, temp_dirs):
        templates_dir, generated_dir = temp_dirs
        # Create a simple docx template
        doc = DocxDocument()
        doc.add_paragraph("Hello {{name}}")
        template_path = templates_dir / "test.docx"
        doc.save(str(template_path))

        engine = TemplateEngine()
        output_path = generated_dir / "output.docx"
        engine.render(template_path, {"name": "World"}, output_path)

        assert output_path.exists()
        result_doc = DocxDocument(str(output_path))
        text = result_doc.paragraphs[0].text
        assert "World" in text
        assert "{{" not in text
