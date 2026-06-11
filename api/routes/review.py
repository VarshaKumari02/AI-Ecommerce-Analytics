from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import crud
import schemas
from database import get_db

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)

@router.post("/", response_model=schemas.Review, status_code=status.HTTP_201_CREATED)
def create_review(review: schemas.ReviewCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_review(db=db, review_in=review)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[schemas.Review])
def read_reviews(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_reviews(db=db, skip=skip, limit=limit)


@router.get("/product/{product_id}", response_model=List[schemas.Review])
def read_product_reviews(product_id: int, db: Session = Depends(get_db)):
    return crud.get_product_reviews(db=db, product_id=product_id)


@router.get("/customer/{customer_id}", response_model=List[schemas.Review])
def read_customer_reviews(customer_id: int, db: Session = Depends(get_db)):
    return crud.get_customer_reviews(db=db, customer_id=customer_id)


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_review(review_id: int, db: Session = Depends(get_db)):
    db_review = crud.get_review(db, review_id=review_id)
    if db_review is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Review with ID {review_id} not found."
        )
    crud.delete_review(db=db, db_review=db_review)
    return None
