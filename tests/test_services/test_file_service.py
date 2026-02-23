import pytest

from api.services.file_service import FileService


class TestGetTemplatePath:
    def test_valid_template(self, file_service, temp_dirs):
        templates_dir, _ = temp_dirs
        (templates_dir / "test.docx").touch()
        path = file_service.get_template_path("test.docx")
        assert path.exists()
        assert path.name == "test.docx"

    def test_traversal_attack(self, file_service):
        with pytest.raises(ValueError, match="Invalid template path"):
            file_service.get_template_path("../../../etc/passwd")

    def test_traversal_with_encoded_dots(self, file_service):
        with pytest.raises((ValueError, FileNotFoundError)):
            file_service.get_template_path("..%2F..%2Fetc/passwd")

    def test_traversal_with_absolute_path(self, file_service):
        with pytest.raises(ValueError, match="Invalid template path"):
            file_service.get_template_path("/etc/passwd")

    def test_missing_template(self, file_service):
        with pytest.raises(FileNotFoundError):
            file_service.get_template_path("nonexistent.docx")


class TestCreateOutputPath:
    def test_creates_subdirectory(self, file_service, temp_dirs):
        _, generated_dir = temp_dirs
        path, relative = file_service.create_output_path("breach_cure_notice")
        assert path.parent.exists()
        assert "breach_cure_notice" in relative
        assert relative.endswith(".docx")

    def test_unique_filenames(self, file_service):
        _, rel1 = file_service.create_output_path("test_type")
        _, rel2 = file_service.create_output_path("test_type")
        assert rel1 != rel2

    def test_sanitizes_type_name(self, file_service):
        path, relative = file_service.create_output_path("../../malicious")
        assert "malicious" in relative
        assert ".." not in relative


class TestGetGeneratedFile:
    def test_valid_file(self, file_service, temp_dirs):
        _, generated_dir = temp_dirs
        subdir = generated_dir / "test_type"
        subdir.mkdir()
        test_file = subdir / "test.docx"
        test_file.touch()
        result = file_service.get_generated_file("test_type/test.docx")
        assert result.exists()

    def test_traversal_attack(self, file_service):
        with pytest.raises(ValueError, match="Invalid file path"):
            file_service.get_generated_file("../../etc/passwd")

    def test_traversal_with_absolute_path(self, file_service):
        with pytest.raises(ValueError, match="Invalid file path"):
            file_service.get_generated_file("/etc/passwd")

    def test_missing_file(self, file_service):
        with pytest.raises(FileNotFoundError):
            file_service.get_generated_file("test_type/nonexistent.docx")
