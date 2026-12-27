
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from database import SessionLocal
from models import Delivery, Match
from websocket_manager import manager

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    matchId: int,
    since: int = 0
):
    db = SessionLocal()

    connected = False

    try:
        match = db.query(Match).filter(
            Match.id == matchId
        ).first()

        if not match:
            await websocket.close(code=1008)
            return

        await manager.connect(websocket, matchId)
        connected = True

        print(f"WebSocket connected for match {matchId}")

        deliveries = db.query(Delivery).filter(
            Delivery.match_id == matchId,
            Delivery.sequence_number > since
        ).order_by(
            Delivery.innings.asc(),
            Delivery.sequence_number.asc()
        ).all()

        db.close()
        for delivery in deliveries:
            await websocket.send_json({
                "type": "ball",
                "seq": delivery.sequence_number,
                "innings": delivery.innings,
                "total_runs": delivery.total_runs,
                "wicket_type": delivery.wicket_type
            })

        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        print(f"WebSocket disconnected for match {matchId}")

    except Exception as e:
        print("WebSocket error:", repr(e))

    finally:
        if connected:
            manager.disconnect(websocket, matchId)

        db.close()


