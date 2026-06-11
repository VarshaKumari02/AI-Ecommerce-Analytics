from sqlalchemy.orm import Session
from sqlalchemy import func
from models.category import Category
from models.product import Product
from models.customer import Customer
from models.order import Order
from models.order_item import OrderItem
from models.review import Review

def get_category_revenue(db: Session):
    """
    Returns total revenue generated per product category.
    """
    results = (
        db.query(
            Category.name.label("category_name"),
            func.sum(OrderItem.quantity * OrderItem.unit_price).label("total_revenue")
        )
        .join(Product, OrderItem.product_id == Product.id)
        .join(Category, Product.category_id == Category.id)
        .group_by(Category.name)
        .order_by(func.sum(OrderItem.quantity * OrderItem.unit_price).desc())
        .all()
    )
    return results

def get_top_spenders(db: Session, limit: int = 5):
    """
    Returns customers who spent the most.
    """
    results = (
        db.query(
            Customer.name.label("customer_name"),
            Customer.email.label("email"),
            func.count(Order.id).label("total_orders"),
            func.sum(Order.total_amount).label("total_spent")
        )
        .join(Order, Customer.id == Order.customer_id)
        .group_by(Customer.id, Customer.name, Customer.email)
        .order_by(func.sum(Order.total_amount).desc())
        .limit(limit)
        .all()
    )
    return results

def get_product_ratings(db: Session):
    """
    Returns average rating and review count per product.
    """
    results = (
        db.query(
            Product.name.label("product_name"),
            func.avg(Review.rating).label("average_rating"),
            func.count(Review.id).label("review_count")
        )
        .outerjoin(Review, Product.id == Review.product_id)
        .group_by(Product.id, Product.name)
        .order_by(func.avg(Review.rating).desc())
        .all()
    )
    # Convert average_rating float/Decimal to round float if present
    parsed_results = []
    for r in results:
        parsed_results.append({
            "product_name": r.product_name,
            "average_rating": round(float(r.average_rating), 1) if r.average_rating else None,
            "review_count": r.review_count
        })
    return parsed_results
