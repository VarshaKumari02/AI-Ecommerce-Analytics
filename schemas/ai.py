from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class AIQueryRequest(BaseModel):
    prompt: str = Field(..., description="The natural language question to execute against the database")

class ChartMetadata(BaseModel):
    x_column: Optional[str] = Field(None, description="The column to use for the X-axis")
    y_columns: Optional[List[str]] = Field(None, description="The column(s) to use for the Y-axis")

class AIQueryResponse(BaseModel):
    sql_query: str = Field(..., description="The generated SQL query executed against the database")
    chart_type: str = Field(..., description="The recommended chart type (e.g., Bar Chart, Line Chart, Pie Chart, Multi-Line Chart, Table)")
    reasoning: str = Field(..., description="Reasoning for selecting this chart type")
    data: List[Dict[str, Any]] = Field(..., description="The raw database query results")
    chart_metadata: Optional[ChartMetadata] = Field(None, description="Metadata detailing X and Y plotting columns")
    chart_image: Optional[str] = Field(None, description="Base64 encoded Matplotlib PNG chart image")

