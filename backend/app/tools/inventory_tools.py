
from fastapi import HTTPException

from backend.app.database import SessionLocal
from backend.app.schemas_stock import (
    StockUpdatePreviewRequest,
)
from backend.app.services.stock_service import (
    create_stock_preview,
    approve_stock_preview,
)


def create_stock_update_preview(
    product_id: int,
    quantity_to_add: float
) -> dict:
    """Create a persistent stock preview without changing inventory."""

    db = SessionLocal()

    try:
        request = StockUpdatePreviewRequest(
            product_id=product_id,
            quantity_to_add=quantity_to_add
        )

        result = create_stock_preview(request, db)

        return {
            "success": True,
            **result,
            "expires_at": result["expires_at"].isoformat(),
            "message": (
                "Stock preview created. Ask for explicit confirmation "
                "before approving."
            )
        }

    except HTTPException as exc:
        db.rollback()
        return {"success": False, "message": str(exc.detail)}

    except Exception:
        db.rollback()
        return {
            "success": False,
            "message": "Unable to create stock preview."
        }

    finally:
        db.close()


def approve_stock_update_preview(
    preview_token: str,
    confirm: bool
) -> dict:
    """Approve a specific pending stock preview after confirmation."""

    if confirm is not True:
        return {
            "success": False,
            "message": "Explicit confirmation is required."
        }

    db = SessionLocal()

    try:
        result = approve_stock_preview(preview_token, db)

        return {
            "success": True,
            **result
        }

    except HTTPException as exc:
        db.rollback()
        return {"success": False, "message": str(exc.detail)}

    except Exception:
        db.rollback()
        return {
            "success": False,
            "message": "Unable to approve stock preview."
        }

    finally:
        db.close()
