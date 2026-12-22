from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Match, Team
from dependencies import admin_required
from schemas import MatchCreate, MatchResponse

router = APIRouter(
    prefix="/matches",
    tags=["Matches"]
)


@router.post("/", response_model=MatchResponse)
def create_match(
    match: MatchCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required)
):
    if match.team1_id == match.team2_id:
        raise HTTPException(
            status_code=400,
            detail="A team cannot play against itself"
        )

    team1 = db.query(Team).filter(
        Team.id == match.team1_id
    ).first()

    team2 = db.query(Team).filter(
        Team.id == match.team2_id
    ).first()

    if not team1 or not team2:
        raise HTTPException(
            status_code=404,
            detail="One or both teams not found"
        )

    new_match = Match(
        team1_id=match.team1_id,
        team2_id=match.team2_id,
        venue=match.venue,
        match_type=match.match_type,
        created_by=current_user.id
    )

    db.add(new_match)
    db.commit()
    db.refresh(new_match)

    return new_match


@router.get("/", response_model=list[MatchResponse])
def get_matches(db: Session = Depends(get_db)):
    return db.query(Match).all()


@router.get("/{match_id}", response_model=MatchResponse)
def get_match(
    match_id: int,
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    return match