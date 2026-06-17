import re
from typing import Set, Dict, Any

TABLE_SCHEMAS = {
    "categories": {
        "index": 1,
        "schema": """1. categories:
   - id: SERIAL (Integer, Primary Key)
   - name: VARCHAR(100) (Unique)
   - description: TEXT""",
        "keywords": {
            "category", "categories", "description", "genre", "type", "group", "classification",
            "shoes", "electronics", "clothing", "accessories", "books", "home", "kitchen",
            "beauty", "personal", "care", "toys", "games", "groceries", "sports", "fitness"
        }
    },
    "products": {
        "index": 2,
        "schema": """2. products:
   - id: SERIAL (Integer, Primary Key)
   - name: VARCHAR(255)
   - category_id: INTEGER (Foreign Key to categories.id)
   - price: NUMERIC(10, 2)
   - stock: INTEGER""",
        "keywords": {"product", "products", "item", "items", "price", "cost", "stock", "inventory", "availability", "quantity"}
    },
    "customers": {
        "index": 3,
        "schema": """3. customers:
   - id: SERIAL (Integer, Primary Key)
   - name: VARCHAR(255)
   - email: VARCHAR(255) (Unique)
   - city: VARCHAR(100)""",
        "keywords": {"customer", "customers", "user", "users", "buyer", "buyers", "email", "city", "location", "address", "name"}
    },
    "orders": {
        "index": 4,
        "schema": """4. orders:
   - id: SERIAL (Integer, Primary Key)
   - customer_id: INTEGER (Foreign Key to customers.id)
   - order_date: TIMESTAMP WITH TIME ZONE
   - total_amount: NUMERIC(12, 2)""",
        "keywords": {"order", "orders", "sale", "sales", "purchase", "purchases", "date", "total", "amount", "revenue", "transaction", "transactions"}
    },
    "order_items": {
        "index": 5,
        "schema": """5. order_items:
   - id: SERIAL (Integer, Primary Key)
   - order_id: INTEGER (Foreign Key to orders.id)
   - product_id: INTEGER (Foreign Key to products.id)
   - quantity: INTEGER
   - unit_price: NUMERIC(10, 2)""",
        "keywords": {"quantity", "unit_price", "units", "items bought", "sales details", "order details"}
    },
    "reviews": {
        "index": 6,
        "schema": """6. reviews:
   - id: SERIAL (Integer, Primary Key)
   - customer_id: INTEGER (Foreign Key to customers.id)
   - product_id: INTEGER (Foreign Key to products.id)
   - rating: INTEGER (1 to 5)
   - review_text: TEXT
   - review_date: TIMESTAMP WITH TIME ZONE""",
        "keywords": {"review", "reviews", "rating", "ratings", "comment", "comments", "star", "stars", "feedback", "opinion"}
    }
}

# Define dependencies so that if a table is selected, key tables are also pulled
TABLE_DEPENDENCIES = {
    "order_items": ["products", "orders"],
    "reviews": ["customers", "products"],
    "orders": ["customers"]
}

def prune_schema(prompt: str) -> str:
    """
    Analyzes the user's prompt, identifies matching tables based on keywords,
    resolves relationships, and outputs the pruned schema definition.
    Falls back to the full schema if no tables match.
    """
    if not prompt:
        return _get_full_schema()

    # Clean and tokenize the prompt
    cleaned_prompt = re.sub(r'[^\w\s]', ' ', prompt.lower())
    tokens = set(cleaned_prompt.split())

    selected_tables = set()

    # Match tokens against table keywords
    for table_name, meta in TABLE_SCHEMAS.items():
        # Check direct keyword matches
        if any(keyword in tokens for keyword in meta["keywords"]):
            selected_tables.add(table_name)
        # Check column/table name direct substring matches
        elif table_name in cleaned_prompt:
            selected_tables.add(table_name)

    # If nothing matched, check partial matches or multi-word keywords
    if not selected_tables:
        for table_name, meta in TABLE_SCHEMAS.items():
            for keyword in meta["keywords"]:
                if keyword in cleaned_prompt:
                    selected_tables.add(table_name)
                    break

    # If no tables matched, fallback to full schema
    if not selected_tables:
        return _get_full_schema()

    # Resolve dependencies
    resolved_tables = set(selected_tables)
    for table in selected_tables:
        if table in TABLE_DEPENDENCIES:
            for dep in TABLE_DEPENDENCIES[table]:
                resolved_tables.add(dep)

    # 1. categories + orders/order_items
    if "categories" in resolved_tables and ("orders" in resolved_tables or "order_items" in resolved_tables):
        resolved_tables.add("products")
        resolved_tables.add("order_items")
    # 2. products + orders
    if "products" in resolved_tables and "orders" in resolved_tables:
        resolved_tables.add("order_items")
    # 3. categories + reviews
    if "categories" in resolved_tables and "reviews" in resolved_tables:
        resolved_tables.add("products")

    # Sort tables by their index to maintain structured order
    sorted_tables = sorted(
        list(resolved_tables),
        key=lambda x: TABLE_SCHEMAS[x]["index"]
    )

    # Construct the pruned schema string
    pruned_schema_list = [TABLE_SCHEMAS[t]["schema"] for t in sorted_tables]
    return "\n".join(pruned_schema_list)

def _get_full_schema() -> str:
    """Returns the full schema definition sorted by index."""
    sorted_tables = sorted(
        list(TABLE_SCHEMAS.keys()),
        key=lambda x: TABLE_SCHEMAS[x]["index"]
    )
    return "\n".join([TABLE_SCHEMAS[t]["schema"] for t in sorted_tables])
