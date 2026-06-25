from pydantic import BaseModel
from src.models.job import JobStatus


class JobCreate(BaseModel):
    """Job 생성 요청"""
    user_id: int
    status: JobStatus = JobStatus.PENDING


class JobUpdate(BaseModel):
    """Job 상태 업데이트 요청"""
    status: JobStatus


class JobResponse(BaseModel):
    """Job 응답"""
    id: int
    user_id: int
    status: str

    model_config = {"from_attributes": True}
