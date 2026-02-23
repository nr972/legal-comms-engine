import re
import uuid
from datetime import datetime, timezone
from pathlib import Path


class FileService:
    def __init__(self, templates_dir: Path, generated_dir: Path) -> None:
        self.templates_dir = templates_dir.resolve()
        self.generated_dir = generated_dir.resolve()

    def get_template_path(self, filename: str) -> Path:
        """Resolve template path, preventing directory traversal."""
        path = (self.templates_dir / filename).resolve()
        if not path.is_relative_to(self.templates_dir):
            raise ValueError(f"Invalid template path: {filename}")
        if not path.exists():
            raise FileNotFoundError(f"Template not found: {filename}")
        return path

    def create_output_path(self, comm_type: str) -> tuple[Path, str]:
        """Create a safe output path and return (absolute_path, relative_filename).

        The relative filename is stored in the database for later retrieval.
        """
        safe_type = re.sub(r"[^a-z0-9_]", "", comm_type.lower())
        subdir = self.generated_dir / safe_type
        subdir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        unique_id = uuid.uuid4().hex[:8]
        filename = f"{safe_type}_{timestamp}_{unique_id}.docx"

        path = (subdir / filename).resolve()
        if not path.is_relative_to(self.generated_dir):
            raise ValueError(f"Invalid output path generated for type: {comm_type}")

        relative = f"{safe_type}/{filename}"
        return path, relative

    def get_generated_file(self, relative_path: str) -> Path:
        """Resolve a stored relative path back to an absolute path, with traversal check."""
        path = (self.generated_dir / relative_path).resolve()
        if not path.is_relative_to(self.generated_dir):
            raise ValueError(f"Invalid file path: {relative_path}")
        if not path.exists():
            raise FileNotFoundError(f"Generated file not found: {relative_path}")
        return path
