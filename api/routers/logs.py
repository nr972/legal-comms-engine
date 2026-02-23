from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from api.dependencies import get_db
from api.models.communication import CommunicationLog
from api.schemas.communication_types import CommunicationType
from api.schemas.responses import LogEntry, LogListResponse

router = APIRouter(tags=["logs"])


@router.get("/communications", response_model=LogListResponse)
async def list_communications(
    communication_type: CommunicationType | None = None,
    status: str | None = Query(None, pattern=r"^(draft|sent|final)$"),
    author: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    search: str | None = Query(None, max_length=255),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> LogListResponse:
    """List communications with optional filters and pagination."""
    query = db.query(CommunicationLog)

    if communication_type:
        query = query.filter(CommunicationLog.communication_type == communication_type.value)
    if status:
        query = query.filter(CommunicationLog.status == status)
    if author:
        query = query.filter(CommunicationLog.author.ilike(f"%{author}%"))
    if date_from:
        query = query.filter(CommunicationLog.created_at >= datetime.combine(date_from, datetime.min.time(), tzinfo=timezone.utc))
    if date_to:
        query = query.filter(CommunicationLog.created_at <= datetime.combine(date_to, datetime.max.time(), tzinfo=timezone.utc))
    if search:
        query = query.filter(
            CommunicationLog.summary.ilike(f"%{search}%")
            | CommunicationLog.recipient.ilike(f"%{search}%")
        )

    total = query.count()
    items = query.order_by(CommunicationLog.created_at.desc()).offset(skip).limit(limit).all()

    return LogListResponse(total=total, items=[LogEntry.model_validate(item) for item in items])


@router.patch("/communications/{comm_id}/status", response_model=LogEntry)
async def update_communication_status(
    comm_id: str,
    status: str = Query(..., pattern=r"^(draft|sent|final)$"),
    db: Session = Depends(get_db),
) -> LogEntry:
    """Update the status of a communication."""
    log_entry = db.query(CommunicationLog).filter_by(id=comm_id).first()
    if not log_entry:
        raise HTTPException(status_code=404, detail="Communication not found")

    log_entry.status = status
    log_entry.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(log_entry)

    return LogEntry.model_validate(log_entry)
