from datetime import datetime

from pydantic import BaseModel
from src.models.job import JobStatus


class JobCreate(BaseModel):
    """Job 생성 요청. 생성된 Job은 항상 PENDING 상태로 시작한다."""
    user_id: int


class JobUpdate(BaseModel):
    """Job 상태 업데이트 요청. 허용된 전환만 가능하다."""
    status: JobStatus


class JobResponse(BaseModel):
    """Job 응답"""
    id: int
    user_id: int
    status: str
    retry_count: int
    created_at: datetime | None
    started_at: datetime | None
    completed_at: datetime | None

    model_config = {"from_attributes": True}
