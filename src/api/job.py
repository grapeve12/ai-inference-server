from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.db.dependency import get_db
from src.models.job import Job
from src.models.user import User
from src.schemas.job import JobCreate, JobUpdate, JobResponse

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(job: JobCreate, db: Session = Depends(get_db)):
    """새로운 Job 생성"""
    # 사용자 존재 여부 확인
    user = db.query(User).filter(User.id == job.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="사용자를 찾을 수 없습니다."
        )
    
    db_job = Job(
        user_id=job.user_id,
        status=job.status
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """특정 Job 조회"""
    db_job = db.query(Job).filter(Job.id == job_id).first()
    if not db_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job을 찾을 수 없습니다."
        )
    return db_job


@router.get("", response_model=list[JobResponse])
def list_jobs(user_id: int = None, db: Session = Depends(get_db)):
    """모든 Job 조회 (선택: 특정 사용자의 Job만)"""
    query = db.query(Job)
    
    if user_id:
        query = query.filter(Job.user_id == user_id)
    
    jobs = query.all()
    return jobs


@router.put("/{job_id}", response_model=JobResponse)
def update_job(job_id: int, job: JobUpdate, db: Session = Depends(get_db)):
    """Job 상태 업데이트"""
    db_job = db.query(Job).filter(Job.id == job_id).first()
    if not db_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job을 찾을 수 없습니다."
        )
    
    db_job.status = job.status
    db.commit()
    db.refresh(db_job)
    return db_job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(job_id: int, db: Session = Depends(get_db)):
    """Job 삭제"""
    db_job = db.query(Job).filter(Job.id == job_id).first()
    if not db_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job을 찾을 수 없습니다."
        )
    
    db.delete(db_job)
    db.commit()
