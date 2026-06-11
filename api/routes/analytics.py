from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

import crud
import schemas
from database import get_db

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)

@router.get("/revenue-by-category", response_model=List[schemas.CategoryRevenueReport])
def read_category_revenue(db: Session = Depends(get_db)):
    return crud.get_category_revenue(db)


@router.get("/top-spenders", response_model=List[schemas.TopSpenderReport])
def read_top_spenders(limit: int = 5, db: Session = Depends(get_db)):
    return crud.get_top_spenders(db, limit=limit)


@router.get("/product-ratings", response_model=List[schemas.ProductRatingReport])
def read_product_ratings(db: Session = Depends(get_db)):
    return crud.get_product_ratings(db)
