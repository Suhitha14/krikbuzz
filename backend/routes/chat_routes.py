
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, text

import asyncio
import traceback

from database import get_db
from models import ChatMessage, Match, User
from schemas import ChatMessageCreate, ChatMessageResponse
from dependencies import get_current_user
from websocket_manager import manager
from ai_service import moderate_chat_message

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

    # Rate limit: 5 messages in 10 seconds
    recent_messages = db.query(ChatMessage).filter(
        ChatMessage.user_id == current_user.id,
        ChatMessage.match_id == match_id,
        ChatMessage.created_at >= (
            func.now() - text("INTERVAL '10 seconds'")
        )
    ).count()

    print("USER:", current_user.id)
    print("MATCH:", match_id)
    print("RECENT MESSAGES:", recent_messages)

    if recent_messages >= 5:
        raise HTTPException(
            status_code=429,
            detail="You can send only 5 messages in 10 seconds"
        )

    # AI-based chat moderation
    try:
        is_allowed = await asyncio.to_thread(
            moderate_chat_message,
            message
        )

    except Exception as e:
        print("AI MODERATION ERROR:", repr(e))
        traceback.print_exc()

        raise HTTPException(
            status_code=503,
            detail="Chat moderation is temporarily unavailable. Please try again."
        )

    if not is_allowed:
        raise HTTPException(
            status_code=422,
            detail="Message contains inappropriate content"
        )

    # Save message
    new_message = ChatMessage(
        user_id=current_user.id,
        match_id=match_id,
        message=message
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    response_data = {
        "id": new_message.id,
        "user_id": new_message.user_id,
        "username": current_user.username,
        "match_id": new_message.match_id,
        "message": new_message.message,
        "created_at": new_message.created_at
    }

    # Broadcast message to connected users
    await manager.broadcast(
        match_id,
        {
            "type": "chat",
            **response_data,
            "created_at": new_message.created_at.isoformat()
        }
    )

    return response_data


@router.get(
    "/{match_id}/chat",
    response_model=list[ChatMessageResponse]
)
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

    messages = db.query(
        ChatMessage,
        User.username
    ).join(
        User,
        ChatMessage.user_id == User.id
    ).filter(
        ChatMessage.match_id == match_id
    ).order_by(
        ChatMessage.created_at.asc()
    ).all()

    return [
        {
            "id": chat.id,
            "user_id": chat.user_id,
            "username": username,
            "match_id": chat.match_id,
            "message": chat.message,
            "created_at": chat.created_at
        }
        for chat, username in messages
    ]
