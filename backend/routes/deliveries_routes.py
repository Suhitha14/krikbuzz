
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from types import SimpleNamespace
import asyncio

from database import get_db
from models import Delivery, Match
from dependencies import admin_required
from schemas import DeliveryCreate
from websocket_manager import manager
from routes.predictions_routes import score_over_predictions
from ai_service import generate_commentary


router = APIRouter(
    prefix="/matches",
    tags=["Deliveries"]
)


async def generate_and_broadcast_commentary(match_id, delivery_data):
    db = next(get_db())

    try:
        print("Generating AI commentary...")

        commentary = await asyncio.to_thread(
            generate_commentary,
            delivery_data
        )

        delivery = db.query(Delivery).filter(
            Delivery.match_id == match_id,
            Delivery.innings == delivery_data.innings,
            Delivery.sequence_number == delivery_data.sequence_number
        ).first()

        if delivery:
            delivery.commentary = commentary
            db.commit()

        print("AI Commentary Generated:", commentary)

        await manager.broadcast(
            match_id,
            {
                "type": "commentary",
                "seq": delivery_data.sequence_number,
                "innings": delivery_data.innings,
                "commentary": commentary
            }
        )

        print("Commentary saved and broadcast successfully")

    except Exception as e:
        db.rollback()
        print("AI commentary error:", repr(e))

    finally:
        db.close()


@router.post("/{match_id}/deliveries")
async def add_delivery(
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

    # Check completed legal balls
    legal_balls = db.query(Delivery).filter(
        Delivery.match_id == match_id,
        Delivery.innings == delivery.innings,
        Delivery.is_legal == True
    ).count()

    print("TOTAL LEGAL BALLS:", legal_balls)

    # Score predictions after every completed over
    if legal_balls > 0 and legal_balls % 6 == 0:
        over_number = legal_balls // 6

        print("COMPLETED OVER:", over_number)
        print("SCORING PREDICTIONS...")

        score_over_predictions(
            db,
            match_id,
            delivery.innings,
            over_number
        )

        print("PREDICTIONS SCORED.")
        print("BROADCASTING LEADERBOARD UPDATE...")

        await manager.broadcast(
            match_id,
            {
                "type": "leaderboard_update",
                "innings": delivery.innings,
                "over_number": over_number
            }
        )

        print("LEADERBOARD UPDATE BROADCASTED")

    # Broadcast live ball
    await manager.broadcast(
        match_id,
        {
            "type": "ball",
            "seq": new_delivery.sequence_number,
            "innings": new_delivery.innings,
            "total_runs": new_delivery.total_runs,
            "wicket_type": new_delivery.wicket_type
        }
    )

    # Prepare delivery data for AI commentary
    delivery_data = SimpleNamespace(
        batter_runs=new_delivery.batter_runs,
        extra_runs=new_delivery.extra_runs,
        total_runs=new_delivery.total_runs,
        wicket_type=new_delivery.wicket_type,
        sequence_number=new_delivery.sequence_number,
        innings=new_delivery.innings
    )

    # Generate AI commentary in background
    asyncio.create_task(
        generate_and_broadcast_commentary(
            match_id,
            delivery_data
        )
    )

    return {
        "message": "Delivery added successfully",
        "sequence_number": new_delivery.sequence_number,
        "total_runs": new_delivery.total_runs
    }


@router.get("/{match_id}/score")
def get_score(
    match_id: int,
    innings: int = 1,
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

    deliveries = db.query(Delivery).filter(
        Delivery.match_id == match_id,
        Delivery.innings == innings
    ).all()

    total_runs = sum(d.total_runs for d in deliveries)

    wickets = sum(
        1 for d in deliveries if d.wicket_type
    )

    legal_balls = sum(
        1 for d in deliveries if d.is_legal
    )

    overs = f"{legal_balls // 6}.{legal_balls % 6}"

    run_rate = (
        round(total_runs / (legal_balls / 6), 2)
        if legal_balls > 0 else 0
    )

    return {
        "match_id": match_id,
        "innings": innings,
        "runs": total_runs,
        "wickets": wickets,
        "overs": overs,
        "run_rate": run_rate
    }


@router.get("/{match_id}/deliveries")
def get_deliveries(
    match_id: int,
    innings: int = 1,
    since: int = 0,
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

    deliveries = db.query(Delivery).filter(
        Delivery.match_id == match_id,
        Delivery.innings == innings,
        Delivery.sequence_number > since
    ).order_by(
        Delivery.sequence_number.asc()
    ).all()

    return [
        {
            "id": delivery.id,
            "seq": delivery.sequence_number,
            "innings": delivery.innings,
            "batter_runs": delivery.batter_runs,
            "extra_runs": delivery.extra_runs,
            "total_runs": delivery.total_runs,
            "wicket_type": delivery.wicket_type,
            "commentary": delivery.commentary
        }
        for delivery in deliveries
    ]
