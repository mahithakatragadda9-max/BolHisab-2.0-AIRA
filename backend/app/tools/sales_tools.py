from fastapi import HTTPException

from backend.app.database import SessionLocal
from backend.app.models.customer import Customer
from backend.app.models.product import Product
from backend.app.schemas_sales import SalePreviewRequest
from backend.app.services.sales_service import create_persistent_preview


def find_customer(customer_name: str) -> dict:
    """Find an active customer by name. Never choose between multiple matches."""

    name = customer_name.strip()
    if not name:
        return {"success": False, "message": "Customer name is required."}

    db = SessionLocal()
    try:
        matches = db.query(Customer).filter(
            Customer.name.ilike(f"%{name}%"),
            Customer.is_active == True
        ).limit(10).all()

        if not matches:
            return {"success": False, "message": "No matching customer found."}

        if len(matches) > 1:
            return {
                "success": False,
                "message": "Multiple customers found. Ask the shopkeeper to clarify.",
                "matching_customers": [
                    {"id": c.id, "name": c.name} for c in matches
                ]
            }

        customer = matches[0]
        return {
            "success": True,
            "customer_id": customer.id,
            "customer_name": customer.name
        }
    finally:
        db.close()



def find_product(product_name: str, unit: str = "") -> dict:
    """Find a product by name and optionally filter by unit."""

    name = product_name.strip()
    requested_unit = unit.strip().lower()

    if not name:
        return {"success": False, "message": "Product name is required."}

    db = SessionLocal()
    try:
        query = db.query(Product).filter(
            Product.name.ilike(f"%{name}%"),
            Product.is_active == True
        )

        if requested_unit:
            query = query.filter(
                Product.unit.ilike(requested_unit)
            )

        matches = query.limit(10).all()

        if not matches:
            return {
                "success": False,
                "message": "No matching product found."
            }

        if len(matches) > 1:
            return {
                "success": False,
                "message": "Multiple products found. Ask for clarification.",
                "matching_products": [
                    {
                        "id": p.id,
                        "name": p.name,
                        "unit": p.unit,
                        "selling_price": p.selling_price,
                        "stock_quantity": p.stock_quantity
                    }
                    for p in matches
                ]
            }

        product = matches[0]
        return {
            "success": True,
            "product_id": product.id,
            "product_name": product.name,
            "unit": product.unit,
            "selling_price": product.selling_price,
            "stock_quantity": product.stock_quantity
        }
    finally:
        db.close()



def create_sale_preview(
    customer_id: int,
    items: list[dict],
    paid_amount: float = 0
) -> dict:
    """
    Create a validated, temporary sale preview.
    This does not execute the sale or deduct inventory.
    """

    db = SessionLocal()
    try:
        request = SalePreviewRequest.model_validate({
            "customer_id": customer_id,
            "items": items,
            "paid_amount": paid_amount
        })

        result = create_persistent_preview(request, db)

        return {
            "success": True,
            "preview_token": result["preview_token"],
            "status": result["status"],
            "expires_at": result["expires_at"].isoformat(),
            "transaction": result["transaction"].model_dump(mode="json"),
            "message": "Preview created. Ask for explicit confirmation before approval."
        }

    except HTTPException as exc:
        db.rollback()
        return {"success": False, "message": str(exc.detail)}

    except Exception:
        db.rollback()
        return {
            "success": False,
            "message": "Unable to create sale preview. No sale was executed."
        }

    finally:
        db.close()
def approve_sale_preview(preview_token: str, confirm: bool) -> dict:
    """
    Execute a pending sale only after explicit shopkeeper confirmation.
    """

    if confirm is not True:
        return {
            "success": False,
            "message": "Explicit confirmation is required."
        }

    from backend.app.services.approval_service import execute_approved_preview

    db = SessionLocal()

    try:
        result = execute_approved_preview(preview_token, db)

        return {
            "success": True,
            **result
        }

    except HTTPException as exc:
        db.rollback()
        return {
            "success": False,
            "message": str(exc.detail)
        }

    except Exception:
        db.rollback()
        return {
            "success": False,
            "message": "Unable to complete the sale."
        }

    finally:
        db.close()

def get_inventory_status(product_name: str) -> dict:
    """Read stock details for a product without changing inventory."""

    name = product_name.strip()
    if not name:
        return {"success": False, "message": "Product name is required."}

    db = SessionLocal()
    try:
        matches = db.query(Product).filter(
            Product.name.ilike(f"%{name}%"),
            Product.is_active == True
        ).limit(10).all()

        if not matches:
            return {"success": False, "message": "No matching product found."}

        if len(matches) > 1:
            return {
                "success": False,
                "message": "Multiple products found. Please clarify.",
                "matching_products": [
                    {"id": p.id, "name": p.name, "unit": p.unit}
                    for p in matches
                ]
            }

        product = matches[0]
        return {
            "success": True,
            "product_id": product.id,
            "product_name": product.name,
            "unit": product.unit,
            "stock_quantity": product.stock_quantity,
            "low_stock_threshold": product.low_stock_threshold,
            "is_low_stock": (
                product.stock_quantity <= product.low_stock_threshold
            )
        }
    finally:
        db.close()


def get_low_stock_inventory() -> dict:
    """List all active products at or below their low-stock threshold."""

    db = SessionLocal()
    try:
        products = db.query(Product).filter(
            Product.is_active == True,
            Product.stock_quantity <= Product.low_stock_threshold
        ).all()

        return {
            "success": True,
            "low_stock_products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "unit": p.unit,
                    "stock_quantity": p.stock_quantity,
                    "low_stock_threshold": p.low_stock_threshold
                }
                for p in products
            ],
            "count": len(products)
        }
    finally:
        db.close()

def create_stock_update_preview(product_id: int, quantity_to_add: float) -> dict:
    """Preview a stock addition without changing inventory."""

    if quantity_to_add <= 0:
        return {
            "success": False,
            "message": "Quantity to add must be greater than zero."
        }

    db = SessionLocal()
    try:
        product = db.query(Product).filter(
            Product.id == product_id,
            Product.is_active == True
        ).first()

        if not product:
            return {
                "success": False,
                "message": "Product not found."
            }

        current_stock = product.stock_quantity
        new_stock = current_stock + quantity_to_add

        return {
            "success": True,
            "product_id": product.id,
            "product_name": product.name,
            "unit": product.unit,
            "current_stock": current_stock,
            "quantity_to_add": quantity_to_add,
            "proposed_stock": new_stock,
            "message": (
                f"Add {quantity_to_add} {product.unit} of {product.name}? "
                f"Current stock: {current_stock}. "
                f"Stock after update: {new_stock}."
            )
        }
    finally:
        db.close()

def approve_stock_update(product_id: int, quantity_to_add: float, confirm: bool) -> dict:
    """Update inventory only after explicit shopkeeper confirmation."""

    if confirm is not True:
        return {
            "success": False,
            "message": "Explicit confirmation is required."
        }

    if quantity_to_add <= 0:
        return {
            "success": False,
            "message": "Quantity to add must be greater than zero."
        }

    db = SessionLocal()
    try:
        product = db.query(Product).filter(
            Product.id == product_id,
            Product.is_active == True
        ).with_for_update().first()

        if not product:
            return {
                "success": False,
                "message": "Product not found."
            }

        previous_stock = product.stock_quantity
        product.stock_quantity = previous_stock + quantity_to_add

        db.commit()
        db.refresh(product)

        return {
            "success": True,
            "product_id": product.id,
            "product_name": product.name,
            "unit": product.unit,
            "previous_stock": previous_stock,
            "added_quantity": quantity_to_add,
            "updated_stock": product.stock_quantity,
            "message": (
                f"Stock updated successfully. {product.name} now has "
                f"{product.stock_quantity} {product.unit}."
            )
        }

    except Exception:
        db.rollback()
        return {
            "success": False,
            "message": "Unable to update inventory."
        }
    finally:
        db.close()


