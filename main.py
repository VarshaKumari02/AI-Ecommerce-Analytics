from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import models
from database import engine
from api.router import api_router

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="E-Commerce API",
    description="Production-ready FastAPI application connected to PostgreSQL to manage products, categories, customers, and orders.",
    version="1.0.0"
)

# Mount static files folder
app.mount("/static", StaticFiles(directory="static"), name="static")

# Register unified API router
app.include_router(api_router, prefix="/api")


@app.get("/", tags=["Root"])
def read_root():
    return FileResponse("static/index.html")



