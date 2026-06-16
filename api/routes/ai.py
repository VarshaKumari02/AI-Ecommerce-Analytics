import os
import re
import json
import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List

import schemas
from database import get_db
from api.utils.chart_generator import generate_chart_base64


router = APIRouter(
    prefix="/ai",
    tags=["AI Features"]
)

# Schema structure to guide the LLM
SCHEMA_DEFINITION = """
1. categories:
   - id: SERIAL (Integer, Primary Key)
   - name: VARCHAR(100) (Unique)
   - description: TEXT
2. products:
   - id: SERIAL (Integer, Primary Key)
   - name: VARCHAR(255)
   - category_id: INTEGER (Foreign Key to categories.id)
   - price: NUMERIC(10, 2)
   - stock: INTEGER
3. customers:
   - id: SERIAL (Integer, Primary Key)
   - name: VARCHAR(255)
   - email: VARCHAR(255) (Unique)
   - city: VARCHAR(100)
4. orders:
   - id: SERIAL (Integer, Primary Key)
   - customer_id: INTEGER (Foreign Key to customers.id)
   - order_date: TIMESTAMP WITH TIME ZONE
   - total_amount: NUMERIC(12, 2)
5. order_items:
   - id: SERIAL (Integer, Primary Key)
   - order_id: INTEGER (Foreign Key to orders.id)
   - product_id: INTEGER (Foreign Key to products.id)
   - quantity: INTEGER
   - unit_price: NUMERIC(10, 2)
6. reviews:
   - id: SERIAL (Integer, Primary Key)
   - customer_id: INTEGER (Foreign Key to customers.id)
   - product_id: INTEGER (Foreign Key to products.id)
   - rating: INTEGER (1 to 5)
   - review_text: TEXT
   - review_date: TIMESTAMP WITH TIME ZONE
"""

SYSTEM_PROMPT = f"""
You are an expert PostgreSQL database analyst.
Your task is to take a user's natural language question, look at the database schema, generate a valid PostgreSQL query to answer the question, and select the best chart type to represent the query results.

Database Schema:
{SCHEMA_DEFINITION}

Rules:
1. The SQL query must be compatible with standard PostgreSQL.
2. The recommended chart type must be one of:
   - "Bar Chart" (use for discrete product rankings, category counts, comparisons, etc.)
   - "Line Chart" (use for trends over time, e.g. monthly revenue trend)
   - "Pie Chart" (use for proportions, e.g. category shares, city distribution)
   - "Multi-Line Chart" (use for comparing multiple continuous variables, e.g. monthly orders vs revenue)
   - "Table" (use if the data is purely tabular and doesn't fit a standard chart type, e.g., showing a list of customer details)
3. You must return a JSON object containing:
   - "sql_query": The valid raw PostgreSQL query.
   - "chart_type": One of the chart types listed above.
   - "reasoning": A brief explanation of why this chart was selected.
   - "chart_metadata": A JSON object containing:
     - "x_column": The name of the column in the SELECT clause to use as the X-axis/label (typically string, date, or category).
     - "y_columns": A list of names of numeric columns in the SELECT clause to plot on the Y-axis. For "Pie Chart" or "Line Chart", this should contain the columns to plot. For "Table", this can be empty or null.

Example JSON output structure:
{{
  "sql_query": "SELECT name, stock FROM products ORDER BY stock DESC LIMIT 5;",
  "chart_type": "Bar Chart",
  "reasoning": "A bar chart is suitable for comparing the stock quantity of the top 5 products.",
  "chart_metadata": {{
    "x_column": "name",
    "y_columns": ["stock"]
  }}
}}
"""

FORBIDDEN_KEYWORDS = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|commit|rollback|replace)\b", 
    re.IGNORECASE
)

@router.post("/query", response_model=schemas.AIQueryResponse)
async def ai_query_database(request: schemas.AIQueryRequest, db: Session = Depends(get_db)):
    """
    RAG-like dynamic Natural Language to SQL query compiler with Dynamic Chart Selection.
    Accepts natural language, uses Gemini API to produce SQL & chart recommendation,
    executes the SQL query safely (read-only), and returns the results.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="GROQ_API_KEY environment variable is not configured. Please add it to your .env file."
        )

    # Call Groq API
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": f"User Question: {request.prompt}"
            }
        ],
        "response_format": {
            "type": "json_object"
        }
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers, timeout=15.0)
            
        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Failed to communicate with Groq LLM API. Status code: {response.status_code}. Details: {response.text}"
            )
            
        response_data = response.json()
        llm_text = response_data["choices"][0]["message"]["content"]
        llm_json = json.loads(llm_text)
        
        sql_query = llm_json.get("sql_query")
        chart_type = llm_json.get("chart_type", "Table")
        reasoning = llm_json.get("reasoning", "")
        chart_metadata_dict = llm_json.get("chart_metadata", {})
        
        # Safely extract X and Y columns
        x_col = None
        y_cols = None
        if isinstance(chart_metadata_dict, dict):
            x_col = chart_metadata_dict.get("x_column")
            y_cols = chart_metadata_dict.get("y_columns")
            if isinstance(y_cols, str):
                y_cols = [y_cols]
        
    except (json.JSONDecodeError, KeyError, IndexError) as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse Groq LLM structured output: {str(e)}"
        )
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"HTTP request to Groq LLM failed: {str(e)}"
        )

    # 4. Safe SQL Execution Checks
    if not sql_query:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="LLM failed to generate a SQL query."
        )

    # Regex search for modifying keywords
    if FORBIDDEN_KEYWORDS.search(sql_query):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Execution of database-modifying statements is prohibited. Only SELECT statements are permitted."
        )

    # Execute SQL Query
    try:
        result = db.execute(text(sql_query))
        columns = result.keys()
        data = [dict(zip(columns, row)) for row in result.fetchall()]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to execute generated SQL query: {str(e)}. Generated SQL was: {sql_query}"
        )

    # Generate Matplotlib chart base64 image
    chart_image = None
    if chart_type != "Table" and data:
        chart_image = generate_chart_base64(chart_type, data, x_col, y_cols)

    return schemas.AIQueryResponse(
        sql_query=sql_query,
        chart_type=chart_type,
        reasoning=reasoning,
        data=data,
        chart_metadata=schemas.ChartMetadata(x_column=x_col, y_columns=y_cols) if (x_col or y_cols) else None,
        chart_image=chart_image
    )
