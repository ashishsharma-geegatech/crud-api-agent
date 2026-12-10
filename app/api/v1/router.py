from fastapi import APIRouter
from app.api.v1.endpoints import agent_generator
from app.api.v1.endpoints import samuh_repayments
from app.api.v1.endpoints import Users

api_router = APIRouter()
api_router.include_router(agent_generator.router)
api_router.include_router(samuh_repayments.router)
api_router.include_router(Users.router)

api_router.include_router(Users.router)