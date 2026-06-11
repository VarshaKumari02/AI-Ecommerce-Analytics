from sqlalchemy.orm import Session
from models.customer import Customer
from schemas.customer import CustomerCreate

def get_customer(db: Session, customer_id: int):
    return db.query(Customer).filter(Customer.id == customer_id).first()

def get_customer_by_email(db: Session, email: str):
    return db.query(Customer).filter(Customer.email == email).first()

def get_customers(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Customer).offset(skip).limit(limit).all()

def create_customer(db: Session, customer: CustomerCreate):
    db_customer = Customer(
        name=customer.name,
        email=customer.email,
        city=customer.city
    )
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer
