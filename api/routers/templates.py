from fastapi import APIRouter, HTTPException

from api.schemas.communication_types import (
    COMMUNICATION_TYPE_REGISTRY,
    CommunicationType,
)
from api.schemas.responses import TemplateInfo, TemplateSchema

router = APIRouter(prefix="/templates", tags=["templates"])


@router.get("", response_model=list[TemplateInfo])
async def list_templates() -> list[TemplateInfo]:
    """List all available communication types."""
    return [
        TemplateInfo(
            type_key=config.type_key,
            display_name=config.display_name,
            description=config.description,
        )
        for config in COMMUNICATION_TYPE_REGISTRY.values()
    ]


@router.get("/{type_key}/schema", response_model=TemplateSchema)
async def get_template_schema(type_key: CommunicationType) -> TemplateSchema:
    """Return the JSON Schema for a communication type's fields."""
    config = COMMUNICATION_TYPE_REGISTRY.get(type_key)
    if not config:
        raise HTTPException(status_code=404, detail=f"Communication type not found: {type_key}")
    return TemplateSchema(
        type_key=config.type_key,
        display_name=config.display_name,
        json_schema=config.schema_class.model_json_schema(),
    )
