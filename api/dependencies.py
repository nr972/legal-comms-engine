from collections.abc import Generator

from fastapi import Header, HTTPException
from sqlalchemy.orm import Session

from api.database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_anthropic_key(
    x_anthropic_key: str | None = Header(None),
) -> str:
    """Extract the user-provided Anthropic API key from the request header."""
    if not x_anthropic_key:
        raise HTTPException(
            status_code=400,
            detail="Anthropic API key required. Pass it via the X-Anthropic-Key header.",
        )
    return x_anthropic_key
