
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends
from database import engine, Base
import models
from routes.auth_routes import router as auth_router
from dependencies import get_current_user, admin_required
from models import User
from routes.teams_routes import router as team_router
from routes.players_routes import router as player_router
from routes.matches_routes import router as match_router
from routes.deliveries_routes import router as delivery_router
from routes.websocket_routes import router as websocket_router
from routes.predictions_routes import router as prediction_router
from routes.leaderboard_routes import router as leaderboard_router
from routes.chat_routes import router as chat_router
from routes.ask_match_routes import router as ask_match_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Krikbuzz API",
    description="Real-time Cricket Score Tracking Application",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_origin_regex=r"https://krikbuzz-[a-z0-9-]+-suhitha14\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}

app.include_router(auth_router)
app.include_router(team_router)
app.include_router(player_router)
app.include_router(match_router)
app.include_router(delivery_router)
app.include_router(websocket_router)
app.include_router(prediction_router)
app.include_router(leaderboard_router)
app.include_router(chat_router)
app.include_router(ask_match_router)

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
