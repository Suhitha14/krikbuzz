from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Prediction, Match, Delivery, User
from schemas import PredictionCreate, PredictionResponse
from dependencies import get_current_user

router = APIRouter(
    prefix="/matches",
    tags=["Predictions"]
)


@router.post("/{match_id}/predictions", response_model=PredictionResponse)
def submit_prediction(
    match_id: int,
    prediction: PredictionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    if prediction.predicted_bucket not in ["0-5", "6-10", "11+"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid prediction bucket"
        )

    if prediction.innings not in [1, 2]:
        raise HTTPException(
            status_code=400,
            detail="Invalid innings"
        )

    if prediction.over_number < 1:
        raise HTTPException(
            status_code=400,
            detail="Invalid over number"
        )

    legal_balls = db.query(Delivery).filter(
        Delivery.match_id == match_id,
        Delivery.innings == prediction.innings,
        Delivery.is_legal == True
    ).count()

    if legal_balls > (prediction.over_number - 1) * 6:
        raise HTTPException(
            status_code=400,
            detail="Predictions are locked because the over has started"
        )

    existing_prediction = db.query(Prediction).filter(
        Prediction.match_id == match_id,
        Prediction.user_id == current_user.id,
        Prediction.innings == prediction.innings,
        Prediction.over_number == prediction.over_number
    ).first()

    if existing_prediction:
        raise HTTPException(
            status_code=400,
            detail="You have already predicted for this over"
        )

    new_prediction = Prediction(
        user_id=current_user.id,
        match_id=match_id,
        innings=prediction.innings,
        over_number=prediction.over_number,
        predicted_bucket=prediction.predicted_bucket
    )

    db.add(new_prediction)
    db.commit()
    db.refresh(new_prediction)

    return new_prediction

@router.get("/{match_id}/predictions/me", response_model=list[PredictionResponse])
def get_my_predictions(
    match_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    predictions = db.query(Prediction).filter(
        Prediction.match_id == match_id,
        Prediction.user_id == current_user.id
    ).order_by(
        Prediction.innings.desc(),
        Prediction.over_number.desc()
    ).all()

    return predictions


def score_over_predictions(
    db: Session,
    match_id: int,
    innings: int,
    over_number: int
):
    deliveries = db.query(Delivery).filter(
        Delivery.match_id == match_id,
        Delivery.innings == innings
    ).order_by(
        Delivery.sequence_number.asc()
    ).all()

    legal_balls = 0
    over_runs = 0
    over_completed = False

    for delivery in deliveries:
        current_over = legal_balls // 6 + 1

        if current_over == over_number:
            over_runs += delivery.total_runs

        if delivery.is_legal:
            legal_balls += 1

        if legal_balls == over_number * 6:
            over_completed = True
            break

    if not over_completed:
        return

    if over_runs <= 5:
        actual_bucket = "0-5"
    elif over_runs <= 10:
        actual_bucket = "6-10"
    else:
        actual_bucket = "11+"

    buckets = ["0-5", "6-10", "11+"]

    predictions = db.query(Prediction).filter(
        Prediction.match_id == match_id,
        Prediction.innings == innings,
        Prediction.over_number == over_number
    ).all()

    for prediction in predictions:
        predicted_index = buckets.index(prediction.predicted_bucket)
        actual_index = buckets.index(actual_bucket)

        difference = abs(predicted_index - actual_index)

        if difference == 0:
            prediction.points = 10
        elif difference == 1:
            prediction.points = 3
        else:
            prediction.points = 0

    db.commit()
