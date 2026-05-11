from fastapi import APIRouter
from app.modules.user.routes import user_routes, profile_routes

api_router = APIRouter()

# Add all your module routers here
api_router.include_router(user_routes.router, prefix="/users", tags=["Users"])
api_router.include_router(profile_routes.router)#, prefix="/profiles", tags=["Profiles"])
