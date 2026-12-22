from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Player, Team
from dependencies import admin_required
from schemas import PlayerCreate, PlayerResponse

router = APIRouter(
    prefix="/players",
    tags=["Players"]
)


@router.post("/", response_model=PlayerResponse)
def create_player(
    player: PlayerCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required)
):
    team = db.query(Team).filter(
        Team.id == player.team_id
    ).first()

    if not team:
        raise HTTPException(
            status_code=404,
            detail="Team not found"
        )

    new_player = Player(
        name=player.name,
        role=player.role,
        team_id=player.team_id
    )

    db.add(new_player)
    db.commit()
    db.refresh(new_player)

    return new_player


@router.get("/", response_model=list[PlayerResponse])
def get_players(db: Session = Depends(get_db)):
    return db.query(Player).all()