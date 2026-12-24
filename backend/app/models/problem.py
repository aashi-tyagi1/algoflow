import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, Boolean, DateTime, Integer, JSON, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Problem(Base):
    __tablename__ = "problems"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    difficulty: Mapped[str] = mapped_column(String(10), nullable=False)  # easy | medium | hard
    topic_tags: Mapped[list] = mapped_column(JSON, default=list)          # ["arrays", "hashing"]
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    constraints: Mapped[str] = mapped_column(Text, nullable=False)
    examples: Mapped[list] = mapped_column(JSON, default=list)            # [{input, output, explanation}]
    hints_meta: Mapped[dict] = mapped_column(JSON, default=dict)          # {level_1: "...", level_2: "...", ...}
    expected_time_complexity: Mapped[str | None] = mapped_column(String(50), nullable=True)
    expected_space_complexity: Mapped[str | None] = mapped_column(String(50), nullable=True)
    supported_languages: Mapped[list] = mapped_column(JSON, default=lambda: ["cpp", "python", "java"])
    starter_code: Mapped[dict] = mapped_column(JSON, default=dict)        # {cpp: "...", python: "..."}
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    leetcode_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    acceptance_rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    # Relationships
    test_cases: Mapped[list["TestCase"]] = relationship("TestCase", back_populates="problem", lazy="select")
    submissions: Mapped[list["Submission"]] = relationship("Submission", back_populates="problem", lazy="select")
    attempts: Mapped[list["Attempt"]] = relationship("Attempt", back_populates="problem", lazy="select")


class TestCase(Base):
    __tablename__ = "test_cases"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    problem_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("problems.id", ondelete="CASCADE"), nullable=False, index=True
    )
    input_data: Mapped[str] = mapped_column(Text, nullable=False)
    expected_output: Mapped[str] = mapped_column(Text, nullable=False)
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False)
    is_edge_case: Mapped[bool] = mapped_column(Boolean, default=False)
    label: Mapped[str | None] = mapped_column(String(100), nullable=True)   # e.g. "Empty input"
    order_index: Mapped[int] = mapped_column(Integer, default=0)

    # Relationships
    problem: Mapped["Problem"] = relationship("Problem", back_populates="test_cases")
