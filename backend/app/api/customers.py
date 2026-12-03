
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.customer import Customer
from backend.app.schemas import CustomerCreate, CustomerResponse

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("/", response_model=CustomerResponse, status_code=201)
def create_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db)
):
    existing_customer = db.query(Customer).filter(
        Customer.phone == customer_data.phone
    ).first()

    if existing_customer:
        raise HTTPException(
            status_code=409,
            detail="A customer with this phone number already exists."
        )

    new_customer = Customer(
        name=customer_data.name,
        phone=customer_data.phone,
        address=customer_data.address
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return new_customer


@router.get("/", response_model=list[CustomerResponse])
def get_customers(db: Session = Depends(get_db)):
    return db.query(Customer).filter(
        Customer.is_active == True
    ).all()


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_active == True
    ).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    return customer


@router.get("/lookup/{phone}", response_model=CustomerResponse)
def lookup_customer(phone: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(
        Customer.phone == phone,
        Customer.is_active == True
    ).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    return customer
