
from fastapi import FastAPI
from database import engine, Base
import models
from routes.auth_routes import router as auth_router
from dependencies import get_current_user, admin_required
from models import User
from fastapi import Depends
from routes.teams_routes import router as team_router
from routes.players_routes import router as player_router
from routes.matches_routes import router as match_router
from routes.deliveries_routes import router as delivery_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Krikbuzz API",
    description="Real-time Cricket Score Tracking Application",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(team_router)
app.include_router(player_router)
app.include_router(match_router)
app.include_router(delivery_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Krikbuzz API"
    }

@app.get("/health")
def health_check():
    return {
        "status": "Backend is running"
    }


@app.get("/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role.value
    }


@app.get("/admin/test")
def admin_test(current_user: User = Depends(admin_required)):
    return {
        "message": "Welcome Admin"
    }
