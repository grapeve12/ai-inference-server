from datetime import datetime

from sqlalchemy.orm import Session

from src.models.job import Job, JobStatus


class JobRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, job_id: int) -> Job | None:
        return self.db.query(Job).filter(Job.id == job_id).first()

    def get_all(self, user_id: int | None = None) -> list[Job]:
        query = self.db.query(Job)
        if user_id is not None:
            query = query.filter(Job.user_id == user_id)
        return query.all()

    def create(self, user_id: int, status: JobStatus) -> Job:
        job = Job(user_id=user_id, status=status)
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def update_status(
        self,
        job: Job,
        status: JobStatus,
        started_at: datetime | None = None,
        completed_at: datetime | None = None,
    ) -> Job:
        job.status = status
        if started_at is not None:
            job.started_at = started_at
        if completed_at is not None:
            job.completed_at = completed_at
        self.db.commit()
        self.db.refresh(job)
        return job

    def increment_retry_count(self, job: Job) -> Job:
        job.retry_count += 1
        self.db.commit()
        self.db.refresh(job)
        return job

    def delete(self, job: Job) -> None:
        self.db.delete(job)
        self.db.commit()
