from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from api.config import settings
from api.dependencies import get_db
from api.models.communication import CommunicationLog
from api.schemas.requests import GenerateRequest
from api.schemas.responses import GenerateResponse
from api.services.file_service import FileService
from api.services.generator import GenerationError, Generator
from api.services.template_engine import TemplateEngine

router = APIRouter(tags=["communications"])

file_service = FileService(
    templates_dir=settings.templates_dir,
    generated_dir=settings.generated_dir,
)
template_engine = TemplateEngine()
generator = Generator(file_service=file_service, template_engine=template_engine)


@router.post("/communications/generate", response_model=GenerateResponse)
async def generate_communication(
    request: GenerateRequest,
    db: Session = Depends(get_db),
) -> GenerateResponse:
    """Generate a legal communication from a template."""
    # Inject current date into template context
    request.fields["date"] = datetime.now(timezone.utc).strftime("%B %d, %Y")
    request.fields["author"] = request.author

    try:
        log_entry = generator.generate(
            communication_type=request.communication_type,
            fields=request.fields,
            author=request.author,
            recipient=request.recipient,
            db=db,
        )
    except GenerationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

    return GenerateResponse(
        id=log_entry.id,
        communication_type=log_entry.communication_type,
        filename=log_entry.filename,
        recipient=log_entry.recipient,
        author=log_entry.author,
        status=log_entry.status,
        created_at=log_entry.created_at,
        download_url=f"/communications/{log_entry.id}/download",
    )


@router.get("/communications/{comm_id}/download")
async def download_communication(
    comm_id: str,
    db: Session = Depends(get_db),
):
    """Download a generated communication document."""
    log_entry = db.query(CommunicationLog).filter_by(id=comm_id).first()
    if not log_entry:
        raise HTTPException(status_code=404, detail="Communication not found")

    try:
        file_path = file_service.get_generated_file(log_entry.filename)
    except (ValueError, FileNotFoundError) as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    return FileResponse(
        path=str(file_path),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=file_path.name,
        headers={"Content-Disposition": f'attachment; filename="{file_path.name}"'},
    )
