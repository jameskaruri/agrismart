"""AgriSmart AI Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_organization_id, set_organization_context
from app.modules.ai.models import AIConversation, AIMessage, AIAssistant, AIInteraction

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/conversations", status_code=status.HTTP_201_CREATED)
def create_conversation(
    title: str,
    conversation_type: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """Create a new AI conversation"""
    conversation = AIConversation(
        user_id=user_id,
        title=title,
        conversation_type=conversation_type,
        status="active"
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return {
        "id": str(conversation.id),
        "user_id": conversation.user_id,
        "title": conversation.title,
        "conversation_type": conversation.conversation_type,
        "status": conversation.status
    }


@router.get("/conversations")
def list_conversations(
    user_id: str,
    db: Session = Depends(get_db)
):
    """List conversations for user"""
    conversations = db.query(AIConversation).filter(
        AIConversation.user_id == user_id
    ).all()
    return [
        {
            "id": str(conv.id),
            "user_id": conv.user_id,
            "title": conv.title,
            "conversation_type": conv.conversation_type,
            "status": conv.status,
            "created_at": conv.created_at,
            "updated_at": conv.updated_at
        }
        for conv in conversations
    ]


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    """Get conversation by ID"""
    conversation = db.query(AIConversation).filter(
        AIConversation.id == conversation_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    return {
        "id": str(conversation.id),
        "user_id": conversation.user_id,
        "title": conversation.title,
        "conversation_type": conversation.conversation_type,
        "status": conversation.status,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at
    }


@router.post("/conversations/{conversation_id}/messages", status_code=status.HTTP_201_CREATED)
def add_message(
    conversation_id: str,
    role: str,
    content: str,
    user_id: str,
    message_type: str = None,
    db: Session = Depends(get_db)
):
    """Add a message to conversation"""
    conversation = db.query(AIConversation).filter(
        AIConversation.id == conversation_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    if conversation.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User not authorized for this conversation"
        )

    message = AIMessage(
        conversation_id=conversation_id,
        user_id=user_id,
        role=role,
        content=content,
        message_type=message_type
    )
    db.add(message)
    db.commit()
    db.refresh(message)

    return {
        "id": str(message.id),
        "conversation_id": message.conversation_id,
        "user_id": message.user_id,
        "role": message.role,
        "content": message.content,
        "message_type": message.message_type,
        "timestamp": message.timestamp
    }


@router.get("/conversations/{conversation_id}/messages")
def get_conversation_messages(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    """Get all messages in conversation"""
    messages = db.query(AIMessage).filter(
        AIMessage.conversation_id == conversation_id
    ).order_by(AIMessage.timestamp).all()

    return [
        {
            "id": str(msg.id),
            "conversation_id": msg.conversation_id,
            "user_id": msg.user_id,
            "role": msg.role,
            "content": msg.content,
            "message_type": msg.message_type,
            "timestamp": msg.timestamp
        }
        for msg in messages
    ]


@router.post("/interactions", status_code=status.HTTP_201_CREATED)
def log_interaction(
    user_id: str,
    interaction_type: str,
    response_time_ms: int = None,
    tokens_used: int = None,
    success: bool = True,
    conversation_id: str = None,
    assistant_id: str = None,
    db: Session = Depends(get_db)
):
    """Log AI interaction for analytics"""
    interaction = AIInteraction(
        user_id=user_id,
        conversation_id=conversation_id,
        assistant_id=assistant_id,
        interaction_type=interaction_type,
        response_time_ms=response_time_ms,
        tokens_used=tokens_used,
        success=success
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    return {
        "id": str(interaction.id),
        "user_id": interaction.user_id,
        "conversation_id": interaction.conversation_id,
        "assistant_id": interaction.assistant_id,
        "interaction_type": interaction.interaction_type,
        "response_time_ms": interaction.response_time_ms,
        "tokens_used": interaction.tokens_used,
        "success": interaction.success,
        "timestamp": interaction.timestamp
    }