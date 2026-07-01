from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.dependency import get_db
from src.queue.redis_queue import RedisJobQueue, redis_client
from src.repositories.job import JobRepository
from src.repositories.user import UserRepository
from src.services.job import JobService
from src.schemas.job import JobCreate, JobUpdate, JobResponse

router = APIRouter(prefix="/jobs", tags=["jobs"])


def get_job_queue() -> RedisJobQueue:
    return RedisJobQueue(redis_client)


def get_job_service(
    db: Session = Depends(get_db),
    queue: RedisJobQueue = Depends(get_job_queue),
) -> JobService:
    return JobService(JobRepository(db), UserRepository(db), queue)


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(job: JobCreate, service: JobService = Depends(get_job_service)):
    return service.create_job(job)


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, service: JobService = Depends(get_job_service)):
    return service.get_job(job_id)


@router.get("", response_model=list[JobResponse])
def list_jobs(user_id: int = None, service: JobService = Depends(get_job_service)):
    return service.list_jobs(user_id)


@router.put("/{job_id}", response_model=JobResponse)
def update_job(job_id: int, job: JobUpdate, service: JobService = Depends(get_job_service)):
    return service.update_job(job_id, job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(job_id: int, service: JobService = Depends(get_job_service)):
    service.delete_job(job_id)
