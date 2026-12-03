
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas_sales import (
    SalePreviewRequest,
    SaleApprovalRequest,
)
from backend.app.services.sales_service import create_persistent_preview
from backend.app.services.approval_service import execute_approved_preview

router = APIRouter(prefix="/sales", tags=["Sales"])


@router.post("/preview")
def create_sale_preview(
    request: SalePreviewRequest,
    db: Session = Depends(get_db)
):
    return create_persistent_preview(request, db)


@router.post("/{preview_token}/approve")
def approve_sale(
    preview_token: str,
    approval: SaleApprovalRequest,
    db: Session = Depends(get_db)
):
    if not approval.confirm:
        raise HTTPException(
            status_code=400,
            detail="Explicit confirmation is required"
        )

    return execute_approved_preview(preview_token, db)
