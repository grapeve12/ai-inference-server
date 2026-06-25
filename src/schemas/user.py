from pydantic import BaseModel, EmailStr
from datetime import datetime


class UserCreate(BaseModel):
    """User 생성 요청"""
    email: EmailStr


class UserUpdate(BaseModel):
    """User 업데이트 요청"""
    email: EmailStr | None = None


class UserResponse(BaseModel):
    """User 응답"""
    id: int
    email: str
    created_at: datetime

    model_config = {"from_attributes": True} # ORM 객체를 Pydantic 모델로 변환 허용
