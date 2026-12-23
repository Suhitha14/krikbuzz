from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import Prediction, User
from schemas import LeaderboardResponse

from database import get_db
from models import Prediction, User
from schemas import LeaderboardResponse

router = APIRouter(
    prefix="/matches",
    tags=["Leaderboard"]
)


@router.get("/{match_id}/leaderboard", response_model=list[LeaderboardResponse])
def get_leaderboard(
    match_id: int,
    db: Session = Depends(get_db)
):
    results = db.query(
        User.id.label("user_id"),
        User.username,
        func.sum(Prediction.points).label("total_points")
    ).join(
        Prediction,
        Prediction.user_id == User.id
    ).filter(
        Prediction.match_id == match_id
    ).group_by(
        User.id,
        User.username
    ).order_by(
        func.sum(Prediction.points).desc()
    ).all()

    leaderboard = []

    for index, result in enumerate(results, start=1):
        leaderboard.append({
            "rank": index,
            "user_id": result.user_id,
            "username": result.username,
            "total_points": result.total_points
        })

    return leaderboard