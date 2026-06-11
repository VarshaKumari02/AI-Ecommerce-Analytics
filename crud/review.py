from sqlalchemy.orm import Session
from models.review import Review
from models.product import Product
from models.customer import Customer
from schemas.review import ReviewCreate

def get_review(db: Session, review_id: int):
    return db.query(Review).filter(Review.id == review_id).first()

def get_reviews(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Review).offset(skip).limit(limit).all()

def get_product_reviews(db: Session, product_id: int):
    return db.query(Review).filter(Review.product_id == product_id).all()

def get_customer_reviews(db: Session, customer_id: int):
    return db.query(Review).filter(Review.customer_id == customer_id).all()

def create_review(db: Session, review_in: ReviewCreate):
    """
    Creates a new product review.
    Raises ValueError if:
    - Customer does not exist
    - Product does not exist
    - Customer has already reviewed this product
    """
    # 1. Verify customer exists
    customer = db.query(Customer).filter(Customer.id == review_in.customer_id).first()
    if not customer:
        raise ValueError(f"Customer with ID {review_in.customer_id} does not exist.")

    # 2. Verify product exists
    product = db.query(Product).filter(Product.id == review_in.product_id).first()
    if not product:
        raise ValueError(f"Product with ID {review_in.product_id} does not exist.")

    # 3. Check duplicate review constraint
    existing_review = (
        db.query(Review)
        .filter(Review.customer_id == review_in.customer_id, Review.product_id == review_in.product_id)
        .first()
    )
    if existing_review:
        raise ValueError(f"Customer {review_in.customer_id} has already reviewed product {review_in.product_id}.")

    # 4. Create review
    db_review = Review(
        customer_id=review_in.customer_id,
        product_id=review_in.product_id,
        rating=review_in.rating,
        review_text=review_in.review_text
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review

def delete_review(db: Session, db_review: Review):
    db.delete(db_review)
    db.commit()
    return True
