from fastapi import APIRouter, Depends, HTTPException

from api.dependencies import get_anthropic_key
from api.schemas.requests import EnhanceRequest
from api.schemas.responses import EnhanceResponse
from api.services.claude_service import ClaudeService, ClaudeServiceError

router = APIRouter(prefix="/claude", tags=["claude"])

claude_service = ClaudeService()


@router.post("/enhance", response_model=EnhanceResponse)
async def enhance_communication(
    request: EnhanceRequest,
    api_key: str = Depends(get_anthropic_key),
) -> EnhanceResponse:
    """Enhance legal text using Claude for tone and jurisdiction adaptation."""
    try:
        enhanced_text = claude_service.enhance(
            text=request.text,
            api_key=api_key,
            tone=request.tone,
            jurisdiction=request.jurisdiction,
        )
    except ClaudeServiceError as e:
        if "Invalid Anthropic API key" in str(e):
            raise HTTPException(status_code=401, detail=str(e)) from e
        raise HTTPException(status_code=502, detail=str(e)) from e

    return EnhanceResponse(enhanced_text=enhanced_text)
