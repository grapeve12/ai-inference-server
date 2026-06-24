# FastAPI 라우터에서 DB Session을 의존성 주입으로 사용하는 모듈

from sqlalchemy.orm import Session
from src.db.session import SessionLocal


def get_db() -> Session:
    
    """DB Session을 생성하고 반환하는 의존성 함수
    
    FastAPI의 Depends()에서 사용됨
    """
    db = SessionLocal()

    try:
        yield db
    
    finally:
        db.close()
