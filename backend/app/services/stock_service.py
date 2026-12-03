
import secrets
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from backend.app.models.product import Product
from backend.app.models.stock_update_preview import StockUpdatePreview
from backend.app.schemas_stock import StockUpdatePreviewRequest


def create_stock_preview(
    request: StockUpdatePreviewRequest,
    db: Session
):
    product = db.query(Product).filter(
        Product.id == request.product_id,
        Product.is_active == True
    ).first()

    if not product:
        raise HTTPException(404, "Product not found or inactive")

    current_stock = Decimal(str(product.stock_quantity))
    quantity = request.quantity_to_add
    proposed_stock = current_stock + quantity

    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)

    preview = StockUpdatePreview(
        preview_token=token,
        product_id=product.id,
        current_stock=float(current_stock),
        quantity_to_add=float(quantity),
        proposed_stock=float(proposed_stock),
        status="pending",
        expires_at=expires_at
    )

    try:
        db.add(preview)
        db.commit()
        db.refresh(preview)
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Stock update preview created",
        "preview_token": preview.preview_token,
        "status": preview.status,
        "product_name": product.name,
        "current_stock": preview.current_stock,
        "quantity_to_add": preview.quantity_to_add,
        "proposed_stock": preview.proposed_stock,
        "expires_at": preview.expires_at
    }


def approve_stock_preview(token: str, db: Session):
    now = datetime.now(timezone.utc)

    preview = db.query(StockUpdatePreview).filter(
        StockUpdatePreview.preview_token == token
    ).first()

    if not preview:
        raise HTTPException(404, "Stock preview not found")

    if preview.status != "pending":
        raise HTTPException(
            409,
            f"Preview cannot be approved. Status: {preview.status}"
        )

    expires_at = preview.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if now >= expires_at:
        preview.status = "expired"
        db.commit()
        raise HTTPException(410, "Stock preview has expired")

    try:
        # Claim the preview exactly once.
        claim = db.execute(
            update(StockUpdatePreview)
            .where(
                StockUpdatePreview.id == preview.id,
                StockUpdatePreview.status == "pending"
            )
            .values(
                status="completed",
                approved_at=now
            )
        )

        if claim.rowcount != 1:
            raise HTTPException(
                409,
                "This stock preview has already been processed"
            )

        # Update stock only if it still matches the preview snapshot.
        stock_update = db.execute(
            update(Product)
            .where(
                Product.id == preview.product_id,
                Product.is_active == True,
                Product.stock_quantity == preview.current_stock
            )
            .values(stock_quantity=preview.proposed_stock)
        )

        if stock_update.rowcount != 1:
            raise HTTPException(
                409,
                "Stock has changed since preview creation. "
                "Create a new preview."
            )

        db.commit()

        return {
            "message": "Stock updated successfully",
            "preview_token": token,
            "product_id": preview.product_id,
            "previous_stock": preview.current_stock,
            "quantity_added": preview.quantity_to_add,
            "new_stock": preview.proposed_stock,
            "status": "completed"
        }

    except Exception:
        db.rollback()
        raise
