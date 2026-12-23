
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, text

from database import get_db
from models import ChatMessage, Match, User
from schemas import ChatMessageCreate, ChatMessageResponse
from dependencies import get_current_user
from websocket_manager import manager

router = APIRouter(
    prefix="/matches",
    tags=["Fan Chat"]
)


@router.post("/{match_id}/chat", response_model=ChatMessageResponse)
async def send_message(
    match_id: int,
    chat: ChatMessageCreate,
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

    message = chat.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    if len(message) > 500:
        raise HTTPException(
            status_code=400,
            detail="Message cannot exceed 500 characters"
        )

    recent_messages = db.query(ChatMessage).filter(
        ChatMessage.user_id == current_user.id,
        ChatMessage.match_id == match_id,
        ChatMessage.created_at >= (
            func.now() - text("INTERVAL '10 seconds'")
        )
    ).count()

    if recent_messages >= 5:
        raise HTTPException(
            status_code=429,
            detail="You can send only 5 messages in 10 seconds"
        )

    blocked_words = ["spamword1", "spamword2"]

    if any(word in message.lower() for word in blocked_words):
        raise HTTPException(
            status_code=422,
            detail="Message contains inappropriate content"
        )

    new_message = ChatMessage(
        user_id=current_user.id,
        match_id=match_id,
        message=message
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    await manager.broadcast(
        match_id,
        {
            "type": "chat",
            "id": new_message.id,
            "user_id": new_message.user_id,
            "match_id": new_message.match_id,
            "message": new_message.message,
            "created_at": new_message.created_at.isoformat()
        }
    )

    return new_message


@router.get("/{match_id}/chat", response_model=list[ChatMessageResponse])
def get_chat_messages(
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

    messages = db.query(ChatMessage).filter(
        ChatMessage.match_id == match_id
    ).order_by(
        ChatMessage.created_at.asc()
    ).all()

    return messages
