from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Match, Delivery, Player
from sqlalchemy import func
from schemas import AskMatchRequest, AskMatchResponse
from ai_service import answer_match_question

router = APIRouter(
    prefix="/matches",
    tags=["Ask the Match"]
)


@router.post("/{match_id}/ask", response_model=AskMatchResponse)
@router.post("/{match_id}/ask", response_model=AskMatchResponse)
def ask_match(
    match_id: int,
    request: AskMatchRequest,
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
        Delivery.match_id == match_id
    ).order_by(
        Delivery.innings.asc(),
        Delivery.sequence_number.asc()
    ).all()

    innings_context = {}

    for innings_number in [1, 2]:
        innings_deliveries = [
            d for d in deliveries if d.innings == innings_number
        ]

        total_runs = sum(d.total_runs for d in innings_deliveries)

        wickets = sum(
            1 for d in innings_deliveries if d.wicket_type
        )

        legal_balls = sum(
            1 for d in innings_deliveries if d.is_legal
        )

        overs = f"{legal_balls // 6}.{legal_balls % 6}"

        run_rate = (
            round(total_runs / (legal_balls / 6), 2)
            if legal_balls > 0 else 0
        )

        innings_context[innings_number] = {
            "runs": total_runs,
            "wickets": wickets,
            "overs": overs,
            "run_rate": run_rate
        }

    # Calculate batter scores
    batter_scores = {}

    for delivery in deliveries:
        if delivery.striker_id is not None:
            batter_scores[delivery.striker_id] = (
                batter_scores.get(delivery.striker_id, 0)
                + delivery.batter_runs
            )

    top_scorers = []

    if batter_scores:
        players = db.query(Player).filter(
            Player.id.in_(list(batter_scores.keys()))
        ).all()

        player_names = {
            player.id: player.name for player in players
        }

        top_scorers = [
            {
                "player": player_names.get(player_id, "Unknown"),
                "runs": runs
            }
            for player_id, runs in batter_scores.items()
        ]

        top_scorers.sort(
            key=lambda x: x["runs"],
            reverse=True
        )

    # Calculate bowler wickets
    bowler_wickets = {}

    # Run-outs and other non-bowler dismissals are not credited
    non_bowler_dismissals = {
        "run out",
        "retired hurt",
        "retired out",
        "obstructing the field"
    }

    for delivery in deliveries:
        if delivery.bowler_id and delivery.wicket_type:
            wicket_type = delivery.wicket_type.lower().replace("_", " ")

            if wicket_type not in non_bowler_dismissals:
                bowler_wickets[delivery.bowler_id] = (
                    bowler_wickets.get(delivery.bowler_id, 0) + 1
                )

    top_bowlers = []

    if bowler_wickets:
        bowlers = db.query(Player).filter(
            Player.id.in_(list(bowler_wickets.keys()))
        ).all()

        bowler_names = {
            bowler.id: bowler.name for bowler in bowlers
        }

        top_bowlers = [
            {
                "player": bowler_names.get(player_id, "Unknown"),
                "wickets": wickets
            }
            for player_id, wickets in bowler_wickets.items()
        ]

        top_bowlers.sort(
            key=lambda x: x["wickets"],
            reverse=True
        )

    match_context = {
        "match_id": match_id,
        "innings": innings_context,
        "top_scorers": top_scorers[:5],
        "top_bowlers": top_bowlers[:5]
    }

    try:
        answer = answer_match_question(
            request.question,
            match_context
        )

    except Exception as e:
        print("Ask Match AI error:", repr(e))
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable"
        )

    return {
        "question": request.question,
        "answer": answer
    }