from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Legal Communications Engine"
    database_url: str = "sqlite:///./data/legal_comms.db"
    templates_dir: Path = Path(__file__).resolve().parent.parent / "templates"
    generated_dir: Path = Path(__file__).resolve().parent.parent / "generated"
    cors_origins: list[str] = ["http://localhost:8501"]

    model_config = {"env_prefix": "LEGAL_COMMS_", "env_file": ".env"}


settings = Settings()
