from datetime import datetime

from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from src.db.base import Base


class User(Base):
    __tablename__ = "users"     # 테이블 이름 지정

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    email: Mapped[str] = mapped_column(
        unique=True
    )

    created_at: Mapped[datetime] = mapped_column(
        default=datetime.now
    )