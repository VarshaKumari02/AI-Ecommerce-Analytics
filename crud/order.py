from sqlalchemy.orm import Session
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from models.customer import Customer
from schemas.order import OrderCreate

def get_order(db: Session, order_id: int):
    return db.query(Order).filter(Order.id == order_id).first()

def get_orders(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Order).offset(skip).limit(limit).all()

def create_order(db: Session, order_in: OrderCreate):
    """
    Creates an order with order items, handles stock checking/deduction, 
    and dynamically calculates the total price from actual product prices.
    Raises ValueError on invalid operations (out of stock, invalid customer, etc.)
    """
    # 1. Verify customer exists
    customer = db.query(Customer).filter(Customer.id == order_in.customer_id).first()
    if not customer:
        raise ValueError(f"Customer with ID {order_in.customer_id} does not exist.")

    # 2. Check items and compile list
    if not order_in.order_items:
        raise ValueError("An order must contain at least one item.")

    db_order_items = []
    calculated_total = 0

    for item in order_in.order_items:
        # Fetch the product from database
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise ValueError(f"Product with ID {item.product_id} does not exist.")

        # Check stock levels
        if product.stock < item.quantity:
            raise ValueError(
                f"Insufficient stock for product '{product.name}' (ID: {product.id}). "
                f"Requested: {item.quantity}, Available: {product.stock}"
            )

        # Deduct stock
        product.stock -= item.quantity
        
        # Calculate pricing (using actual database product price to prevent client tampering)
        calculated_total += product.price * item.quantity

        # Prepare OrderItem
        db_item = OrderItem(
            product_id=product.id,
            quantity=item.quantity,
            unit_price=product.price
        )
        db_order_items.append(db_item)

    # 3. Create the Order
    db_order = Order(
        customer_id=order_in.customer_id,
        total_amount=calculated_total
    )
    
    db.add(db_order)
    db.flush() # Flushes order to database to populate db_order.id

    # 4. Bind items to the order and add to session
    for db_item in db_order_items:
        db_item.order_id = db_order.id
        db.add(db_item)

    # 5. Commit database changes
    db.commit()
    db.refresh(db_order)
    
    return db_order
