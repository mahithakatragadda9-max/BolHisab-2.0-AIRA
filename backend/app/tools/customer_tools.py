from decimal import Decimal

from sqlalchemy import func

from backend.app.database import SessionLocal
from backend.app.models.customer import Customer
from backend.app.models.sale import Sale


def get_customer_outstanding(customer_name: str) -> dict:
    """
    Read a customer's recorded outstanding credit from BolHisab SQLite.
    This function is read-only.
    """

    name = customer_name.strip()

    if not name:
        return {"success": False, "message": "Customer name is required."}

    db = SessionLocal()

    try:
        customer = db.query(Customer).filter(
            Customer.name.ilike(name),
            Customer.is_active == True
        ).first()

        if not customer:
            matches = db.query(Customer).filter(
                Customer.name.ilike(f"%{name}%"),
                Customer.is_active == True
            ).limit(5).all()

            if len(matches) == 0:
                return {
                    "success": False,
                    "message": f"No customer found matching '{name}'."
                }

            if len(matches) > 1:
                return {
                    "success": False,
                    "message": "Multiple customers found. Please clarify.",
                    "matching_customers": [
                        {"id": item.id, "name": item.name}
                        for item in matches
                    ]
                }

            customer = matches[0]

        result = db.query(
            func.coalesce(func.sum(Sale.balance_amount), 0),
            func.count(Sale.id)
        ).filter(
            Sale.customer_id == customer.id
        ).first()

        outstanding = Decimal(str(result[0] or 0))
        sale_count = result[1]

        return {
            "success": True,
            "customer_id": customer.id,
            "customer_name": customer.name,
            "recorded_outstanding_amount": str(outstanding),
            "currency": "INR",
            "recorded_sales_count": sale_count,
            "message": (
                f"{customer.name} has ₹{outstanding} "
                "in recorded outstanding sale balances."
            )
        }

    except Exception:
        return {
            "success": False,
            "message": "Unable to retrieve customer outstanding balance."
        }

    finally:
        db.close()
