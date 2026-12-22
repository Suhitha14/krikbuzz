from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import Delivery, Match
from dependencies import admin_required
from schemas import DeliveryCreate

router = APIRouter(
    prefix="/matches",
    tags=["Deliveries"]
)


@router.post("/{match_id}/deliveries")
def add_delivery(
    match_id: int,
    delivery: DeliveryCreate,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    if delivery.batting_team_id == delivery.bowling_team_id:
        raise HTTPException(
            status_code=400,
            detail="Batting and bowling teams must be different"
        )

    if {delivery.batting_team_id, delivery.bowling_team_id} != {
        match.team1_id, match.team2_id
    }:
        raise HTTPException(
            status_code=400,
            detail="Teams do not belong to this match"
        )

    if delivery.batter_runs < 0 or delivery.extra_runs < 0:
        raise HTTPException(
            status_code=400,
            detail="Runs cannot be negative"
        )

    last_sequence = db.query(
        func.max(Delivery.sequence_number)
    ).filter(
        Delivery.match_id == match_id,
        Delivery.innings == delivery.innings
    ).scalar()

    sequence_number = (last_sequence or 0) + 1

    total_runs = delivery.batter_runs + delivery.extra_runs

    new_delivery = Delivery(
        match_id=match_id,
        innings=delivery.innings,
        sequence_number=sequence_number,
        batting_team_id=delivery.batting_team_id,
        bowling_team_id=delivery.bowling_team_id,
        striker_id=delivery.striker_id,
        non_striker_id=delivery.non_striker_id,
        bowler_id=delivery.bowler_id,
        batter_runs=delivery.batter_runs,
        extra_runs=delivery.extra_runs,
        total_runs=total_runs,
        extra_type=delivery.extra_type,
        is_legal=delivery.is_legal,
        wicket_type=delivery.wicket_type,
        player_out_id=delivery.player_out_id
    )

    db.add(new_delivery)
    db.commit()
    db.refresh(new_delivery)

    return {
        "message": "Delivery added successfully",
        "sequence_number": new_delivery.sequence_number,
        "total_runs": new_delivery.total_runs
    }