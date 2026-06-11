from fastapi import APIRouter
from api.routes import category, product, customer, analytics, ai, order, review

api_router = APIRouter()

api_router.include_router(category.router)
api_router.include_router(product.router)
api_router.include_router(customer.router)
api_router.include_router(order.router)
api_router.include_router(review.router)
api_router.include_router(analytics.router)
api_router.include_router(ai.router)


