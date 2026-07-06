from datetime import datetime
from enum import Enum

from sqlalchemy import ForeignKey

from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from src.db.base import Base


class JobStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class Job(Base):

    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    status: Mapped[str]

    retry_count: Mapped[int] = mapped_column(default=0)

    # Job 생성 시점. Row 생성과 동시에 자동으로 채워진다.
    created_at: Mapped[datetime | None] = mapped_column(
        nullable=True, default=datetime.now
    )

    # RUNNING 상태로 전환되는 시점. JobService에서 상태 전이 시 채워진다.
    started_at: Mapped[datetime | None] = mapped_column(
        nullable=True, default=None
    )

    # COMPLETED 상태로 전환되는 시점. JobService에서 상태 전이 시 채워진다.
    completed_at: Mapped[datetime | None] = mapped_column(
        nullable=True, default=None
    )