from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Match, Delivery
from schemas import AskMatchRequest, AskMatchResponse
from ai_service import answer_match_question

router = APIRouter(
    prefix="/matches",
    tags=["Ask the Match"]
)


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
        Delivery.match_id == match_id,
        Delivery.innings == 1
    ).order_by(
        Delivery.sequence_number.asc()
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

    match_context = {
        "match_id": match_id,
        "innings": 1,
        "runs": total_runs,
        "wickets": wickets,
        "overs": overs,
        "run_rate": run_rate,
        "total_deliveries": len(deliveries)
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