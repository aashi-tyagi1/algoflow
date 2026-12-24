import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class HintSession(Base):
    __tablename__ = "hint_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    attempt_id: Mapped[str] = mapped_column(String(36), ForeignKey("attempts.id"), nullable=False, unique=True, index=True)
    current_level: Mapped[int] = mapped_column(Integer, default=0)   # 0 = no hints yet
    max_level: Mapped[int] = mapped_column(Integer, default=5)       # max available levels
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    attempt: Mapped["Attempt"] = relationship("Attempt", back_populates="hint_sessions")
    interactions: Mapped[list["HintInteraction"]] = relationship(
        "HintInteraction", back_populates="session", order_by="HintInteraction.requested_at", lazy="select"
    )


class HintInteraction(Base):
    __tablename__ = "hint_interactions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id: Mapped[str] = mapped_column(String(36), ForeignKey("hint_sessions.id"), nullable=False, index=True)
    level: Mapped[int] = mapped_column(Integer, nullable=False)
    hint_text: Mapped[str] = mapped_column(Text, nullable=False)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    # Relationships
    session: Mapped["HintSession"] = relationship("HintSession", back_populates="interactions")
