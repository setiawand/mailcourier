from fastapi import APIRouter
from app.api.api_v1.endpoints import auth, users, campaigns, lists, subscribers, templates

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(campaigns.router, prefix="/campaigns", tags=["campaigns"])
api_router.include_router(lists.router, prefix="/lists", tags=["lists"])
api_router.include_router(subscribers.router, prefix="/subscribers", tags=["subscribers"])
api_router.include_router(templates.router, prefix="/templates", tags=["templates"])