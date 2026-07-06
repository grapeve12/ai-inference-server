# Handles business logic for Job resources, including state transition validation.
from datetime import datetime

from src.models.job import Job, JobStatus
from src.pubsub.job_event_publisher import JobEventPublisher
from src.queue.base import JobQueue
from src.repositories.job import JobRepository
from src.repositories.user import UserRepository
from src.schemas.job import JobCreate, JobUpdate
from src.exceptions import NotFoundError
from src.services.job_state_machine import validate_transition


class JobService:
    def __init__(
        self,
        job_repo: JobRepository,
        user_repo: UserRepository,
        job_queue: JobQueue,
        publisher: JobEventPublisher | None = None,
    ):
        self.job_repo = job_repo
        self.user_repo = user_repo
        self.job_queue = job_queue
        self.publisher = publisher

    def create_job(self, data: JobCreate) -> Job:
        if not self.user_repo.get_by_id(data.user_id):
            raise NotFoundError("사용자를 찾을 수 없습니다.")
        job = self.job_repo.create(data.user_id, JobStatus.PENDING)
        self.job_queue.enqueue(job.id)
        return job

    def get_job(self, job_id: int) -> Job:
        job = self.job_repo.get_by_id(job_id)
        if not job:
            raise NotFoundError("Job을 찾을 수 없습니다.")
        return job

    def list_jobs(self, user_id: int | None = None) -> list[Job]:
        return self.job_repo.get_all(user_id)

    def update_job(self, job_id: int, data: JobUpdate) -> Job:
        job = self.job_repo.get_by_id(job_id)
        if not job:
            raise NotFoundError("Job을 찾을 수 없습니다.")

        current_status = JobStatus(job.status)
        validate_transition(current_status, data.status)

        # 벤치마크 분석을 위해 RUNNING/COMPLETED/FAILED 진입 시점을 기록한다.
        started_at = datetime.now() if data.status == JobStatus.RUNNING else None
        completed_at = (
            datetime.now()
            if data.status in (JobStatus.COMPLETED, JobStatus.FAILED)
            else None
        )

        updated = self.job_repo.update_status(
            job, data.status, started_at=started_at, completed_at=completed_at
        )

        if self.publisher is not None:
            self.publisher.publish(job_id, data.status)

        return updated

    def increment_retry_count(self, job_id: int) -> Job:
        job = self.job_repo.get_by_id(job_id)
        if not job:
            raise NotFoundError("Job을 찾을 수 없습니다.")
        return self.job_repo.increment_retry_count(job)

    def delete_job(self, job_id: int) -> None:
        job = self.job_repo.get_by_id(job_id)
        if not job:
            raise NotFoundError("Job을 찾을 수 없습니다.")
        self.job_repo.delete(job)
