import secrets
from datetime import datetime, timedelta, timezone

from backend.app.models.transaction_preview import TransactionPreview
from decimal import Decimal, ROUND_HALF_UP
from fastapi import HTTPException
from sqlalchemy.orm import Session

from backend.app.models.customer import Customer
from backend.app.models.product import Product
from backend.app.schemas_sales import (
    SalePreviewRequest,
    SalePreviewResponse,
    SaleItemPreview,
)


def money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def preview_sale(
    request: SalePreviewRequest,
    db: Session
) -> SalePreviewResponse:

    customer = db.query(Customer).filter(
        Customer.id == request.customer_id,
        Customer.is_active == True
    ).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    preview_items = []
    total = Decimal("0")

    for item in request.items:
        product = db.query(Product).filter(
            Product.id == item.product_id,
            Product.is_active == True
        ).first()

        if not product:
            raise HTTPException(
                status_code=404,
                detail=f"Product {item.product_id} not found"
            )

        quantity = Decimal(str(item.quantity))
        available = Decimal(str(product.stock_quantity))

        if quantity > available:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {product.name}. "
                       f"Available: {available}"
            )

        unit_price = money(Decimal(str(product.selling_price)))
        subtotal = money(quantity * unit_price)
        total += subtotal

        preview_items.append(
            SaleItemPreview(
                product_id=product.id,
                product_name=product.name,
                quantity=quantity,
                unit_price=unit_price,
                subtotal=subtotal
            )
        )

    total = money(total)
    paid = money(request.paid_amount)

    if paid > total:
        raise HTTPException(
            status_code=400,
            detail="Paid amount cannot exceed the sale total"
        )

    balance = money(total - paid)

    if balance == 0:
        status = "paid"
    elif paid == 0:
        status = "unpaid"
    else:
        status = "partial"

    return SalePreviewResponse(
        customer_id=customer.id,
        customer_name=customer.name,
        items=preview_items,
        total_amount=total,
        paid_amount=paid,
        balance_amount=balance,
        payment_status=status
    )

def create_persistent_preview(
    request: SalePreviewRequest,
    db: Session
):
    # Calculate and validate the transaction first.
    preview = preview_sale(request, db)

    token = secrets.token_urlsafe(32)

    stored_items = [
        {
            "product_id": item.product_id,
            "product_name": item.product_name,
            "quantity": str(item.quantity),
            "unit_price": str(item.unit_price),
            "subtotal": str(item.subtotal),
        }
        for item in preview.items
    ]

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)

    transaction = TransactionPreview(
        preview_token=token,
        customer_id=preview.customer_id,
        items=stored_items,
        total_amount=preview.total_amount,
        paid_amount=preview.paid_amount,
        balance_amount=preview.balance_amount,
        status="pending",
        expires_at=expires_at,
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return {
        "preview_token": transaction.preview_token,
        "status": transaction.status,
        "expires_at": transaction.expires_at,
        "transaction": preview,
    }
