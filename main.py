from fastapi import FastAPI
import models
from database import engine
from api.router import api_router

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="E-Commerce API",
    description="Production-ready FastAPI application connected to PostgreSQL to manage products, categories, customers, and orders.",
    version="1.0.0"
)

# Register unified API router
app.include_router(api_router)


@app.get("/", tags=["Root"])
def read_root():
    return {
        "message": "Welcome to the E-Commerce API!",
        "docs_url": "/docs",
        "redoc_url": "/redoc"
    }


