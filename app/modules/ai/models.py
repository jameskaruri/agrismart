"""AgriSmart AI Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func, func
from app.core.database import Base


class AIConversation(Base):
    """AI conversation session"""
    __tablename__ = "ai_conversations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    title = Column(String)  # Optional title for the conversation
    conversation_type = Column(String(50))  # e.g., "crop_advisor", "livestock_health", "weather_forecast"
    status = Column(String(50), default="active")  # active, archived, deleted

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="ai_conversations")
    messages = relationship("AIMessage", back_populates="conversation", order_by="AIMessage.timestamp")


class AIMessage(Base):
    """Individual AI message in conversation"""
    __tablename__ = "ai_messages"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String(36), ForeignKey("ai_conversations.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    role = Column(String)  # "user", "assistant", "system"
    content = Column(Text, nullable=False)
    message_type = Column(String(50))  # e.g., "text", "analysis", "recommendation"

    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    conversation = relationship("AIConversation", back_populates="messages")
    user = relationship("User", back_populates="ai_messages")


class AIAssistant(Base):
    """AI assistant configuration"""
    __tablename__ = "ai_assistants"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    name = Column(String(100), nullable=False)  # e.g., "crop_expert", "livestock_specialist"
    model = Column(String)  # AI model used (e.g., "gpt-4", "claude-3")
    system_prompt = Column(Text)  # System prompt for the AI assistant
    description = Column(Text)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="ai_assistants")
    conversations = relationship("AIConversation", back_populates="assistant")


class AIInteraction(Base):
    """AI interaction tracking for analytics"""
    __tablename__ = "ai_interactions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    conversation_id = Column(String(36), ForeignKey("ai_conversations.id"), nullable=True)
    assistant_id = Column(String(36), ForeignKey("ai_assistants.id"), nullable=True)
    interaction_type = Column(String(50))  # e.g., "text_query", "image_analysis"
    response_time_ms = Column(Integer)  # Time taken to generate response
    tokens_used = Column(Integer)  # Number of tokens consumed
    success = Column(Boolean, default=True)  # Whether the interaction was successful

    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="ai_interactions")
    conversation = relationship("AIConversation", back_populates="interactions")
    assistant = relationship("AIAssistant", back_populates="interactions")