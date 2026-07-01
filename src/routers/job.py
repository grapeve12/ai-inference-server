import json

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse, ServerSentEvent

from src.db.dependency import get_db
from src.pubsub.job_event_publisher import JobEventPublisher
from src.pubsub.job_event_subscriber import subscribe_job_events
from src.queue.redis_queue import RedisJobQueue, redis_client
from src.repositories.job import JobRepository
from src.repositories.user import UserRepository
from src.services.job import JobService
from src.schemas.job import JobCreate, JobUpdate, JobResponse

router = APIRouter(prefix="/jobs", tags=["jobs"])


def get_job_queue() -> RedisJobQueue:
    return RedisJobQueue(redis_client)


def get_job_publisher() -> JobEventPublisher:
    return JobEventPublisher(redis_client)


def get_job_service(
    db: Session = Depends(get_db),
    queue: RedisJobQueue = Depends(get_job_queue),
    publisher: JobEventPublisher = Depends(get_job_publisher),
) -> JobService:
    return JobService(JobRepository(db), UserRepository(db), queue, publisher)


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


@router.get("/{job_id}/events")
async def stream_job_events(
    job_id: int,
    request: Request,
    service: JobService = Depends(get_job_service),
):
    service.get_job(job_id)  # Job 존재 여부 검증

    async def event_generator():
        async for event in subscribe_job_events(job_id, request):
            if event is None:
                yield ServerSentEvent(comment="heartbeat")
            else:
                yield ServerSentEvent(data=json.dumps(event))

    return EventSourceResponse(event_generator())
