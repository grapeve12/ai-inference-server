from src.models.job import Job
from src.repositories.job import JobRepository
from src.repositories.user import UserRepository
from src.schemas.job import JobCreate, JobUpdate
from src.exceptions import NotFoundError


class JobService:
    def __init__(self, job_repo: JobRepository, user_repo: UserRepository):
        self.job_repo = job_repo
        self.user_repo = user_repo

    def create_job(self, data: JobCreate) -> Job:
        if not self.user_repo.get_by_id(data.user_id):
            raise NotFoundError("사용자를 찾을 수 없습니다.")
        return self.job_repo.create(data.user_id, data.status)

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
        return self.job_repo.update_status(job, data.status)

    def delete_job(self, job_id: int) -> None:
        job = self.job_repo.get_by_id(job_id)
        if not job:
            raise NotFoundError("Job을 찾을 수 없습니다.")
        self.job_repo.delete(job)
