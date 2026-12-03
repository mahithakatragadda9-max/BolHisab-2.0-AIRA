
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.product import Product
from backend.app.schemas_product import ProductCreate, ProductResponse
from backend.app.schemas_stock import (
    StockUpdatePreviewRequest,
    StockUpdateApprovalRequest,
)
from backend.app.services.stock_service import (
    create_stock_preview,
    approve_stock_preview,
)
router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    new_product = Product(**product_data.model_dump())

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product


@router.get("/", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return db.query(Product).filter(
        Product.is_active == True
    ).all()


@router.get("/low-stock", response_model=list[ProductResponse])
def get_low_stock_products(db: Session = Depends(get_db)):
    return db.query(Product).filter(
        Product.is_active == True,
        Product.stock_quantity <= Product.low_stock_threshold
    ).all()


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.is_active == True
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product
@router.post("/stock/preview")
def create_stock_update_preview(
    request: StockUpdatePreviewRequest,
    db: Session = Depends(get_db)
):
    return create_stock_preview(request, db)


@router.post("/stock/{preview_token}/approve")
def approve_stock_update(
    preview_token: str,
    approval: StockUpdateApprovalRequest,
    db: Session = Depends(get_db)
):
    if not approval.confirm:
        raise HTTPException(
            status_code=400,
            detail="Explicit confirmation is required"
        )

    return approve_stock_preview(preview_token, db)