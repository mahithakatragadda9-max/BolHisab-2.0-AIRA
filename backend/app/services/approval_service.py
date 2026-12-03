
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from backend.app.models.customer import Customer
from backend.app.models.product import Product
from backend.app.models.sale import Sale, SaleItem
from backend.app.models.payment import Payment
from backend.app.models.transaction_preview import TransactionPreview


def execute_approved_preview(token: str, db: Session):
    db.rollback()

    try:
        # 1. Find the exact preview.
        preview = db.query(TransactionPreview).filter(
            TransactionPreview.preview_token == token
        ).first()

        if not preview:
            raise HTTPException(404, "Transaction preview not found")

        if preview.status != "pending":
            raise HTTPException(
                409,
                f"Preview cannot be executed. Current status: {preview.status}"
            )

        # 2. Check expiry.
        expires_at = preview.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        now = datetime.now(timezone.utc)

        if now >= expires_at:
            preview.status = "expired"
            db.commit()
            raise HTTPException(410, "Transaction preview has expired")

        # 3. Verify customer.
        customer = db.query(Customer).filter(
            Customer.id == preview.customer_id,
            Customer.is_active == True
        ).first()

        if not customer:
            raise HTTPException(404, "Customer not found or inactive")

        # 4. Revalidate products and aggregate quantities.
        products = {}
        required_quantities = {}

        for item in preview.items:
            product_id = int(item["product_id"])
            quantity = Decimal(str(item["quantity"]))

            product = db.query(Product).filter(
                Product.id == product_id,
                Product.is_active == True
            ).first()

            if not product:
                raise HTTPException(
                    404,
                    f"Product {product_id} not found or inactive"
                )

            products[product_id] = product

            required_quantities[product_id] = (
                required_quantities.get(product_id, Decimal("0"))
                + quantity
            )

        for product_id, required in required_quantities.items():
            available = Decimal(str(products[product_id].stock_quantity))

            if required > available:
                raise HTTPException(
                    409,
                    f"Insufficient stock for {products[product_id].name}. "
                    f"Available: {available}, required: {required}"
                )

        # 5. Claim the pending preview exactly once.
        claim = db.execute(
            update(TransactionPreview)
            .where(
                TransactionPreview.id == preview.id,
                TransactionPreview.status == "pending"
            )
            .values(
                status="completed",
                approved_at=now,
                completed_at=now
            )
        )

        if claim.rowcount != 1:
            raise HTTPException(
                409,
                "This preview has already been processed"
            )

        # 6. Create the sale.
        sale = Sale(
            customer_id=preview.customer_id,
            total_amount=preview.total_amount,
            paid_amount=preview.paid_amount,
            balance_amount=preview.balance_amount,
            payment_status=(
                "paid" if Decimal(str(preview.balance_amount)) == 0
                else "unpaid" if Decimal(str(preview.paid_amount)) == 0
                else "partial"
            ),
            notes=f"Approved preview: {token}"
        )

        db.add(sale)
        db.flush()

        # 7. Create sale items using the approved price snapshots.
        for item in preview.items:
            db.add(
                SaleItem(
                    sale_id=sale.id,
                    product_id=int(item["product_id"]),
                    quantity=Decimal(str(item["quantity"])),
                    unit_price=Decimal(str(item["unit_price"])),
                    subtotal=Decimal(str(item["subtotal"]))
                )
            )

        # 8. Deduct stock.
        for product_id, quantity in required_quantities.items():
            product = products[product_id]
            product.stock_quantity = float(
                Decimal(str(product.stock_quantity)) - quantity
            )

        # 9. Record payment, if any.
        paid_amount = Decimal(str(preview.paid_amount))

        if paid_amount > 0:
            db.add(
                Payment(
                    sale_id=sale.id,
                    customer_id=preview.customer_id,
                    amount=paid_amount,
                    payment_method="cash",
                    reference=f"Preview {token}"
                )
            )

        # 10. Commit everything together.
        db.commit()
        db.refresh(sale)

        return {
            "message": "Transaction completed successfully",
            "sale_id": sale.id,
            "preview_token": token,
            "customer": customer.name,
            "total_amount": str(sale.total_amount),
            "paid_amount": str(sale.paid_amount),
            "balance_amount": str(sale.balance_amount),
            "payment_status": sale.payment_status,
            "transaction_status": "completed"
        }

    except Exception:
        db.rollback()
        raise
