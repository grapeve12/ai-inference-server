# Executes a single Job: simulates inference and handles retry logic via re-enqueueing.
import logging
import os
import time

from src.models.job import JobStatus
from src.queue.base import JobQueue
from src.schemas.job import JobUpdate
from src.services.job import JobService

logger = logging.getLogger(__name__)

# 최초 실패 이후 최대 재시도 횟수.
# retry_count가 이 값을 초과하면 FAILED 처리한다.
MAX_RETRIES = 3

PROCESSING_TIME_SECONDS = float(os.getenv("PROCESSING_TIME_SECONDS", "10"))

# BENCHMARK_MODE=true: 실패 시 재시도 없이 즉시 FAILED 처리 (BackgroundTasks와 동일 조건으로 비교하기 위함).
BENCHMARK_MODE = os.getenv("BENCHMARK_MODE", "false").lower() == "true"


class JobExecutor:
    def __init__(self, queue: JobQueue, max_retries: int = MAX_RETRIES) -> None:
        self.queue = queue
        self.max_retries = max_retries

    def execute(self, job_id: int, service: JobService) -> None:
        """Job을 실행한다. 실패 시 재시도 횟수에 따라 재큐잉하거나 FAILED 처리한다."""
        logger.info(f"Job {job_id} 처리 시작")
        service.update_job(job_id, JobUpdate(status=JobStatus.RUNNING))

        try:
            # AI 추론 시뮬레이션: 실제 모델 호출로 교체 예정
            time.sleep(PROCESSING_TIME_SECONDS)

            service.update_job(job_id, JobUpdate(status=JobStatus.COMPLETED))
            logger.info(f"Job {job_id} 완료")

        except Exception as e:
            logger.error(f"Job {job_id} 실행 실패: {e}")
            if BENCHMARK_MODE:
                logger.warning(f"Job {job_id} BENCHMARK_MODE: 재시도 없이 즉시 FAILED 처리합니다.")
                service.update_job(job_id, JobUpdate(status=JobStatus.FAILED))
            else:
                self._handle_failure(job_id, service)

    def _handle_failure(self, job_id: int, service: JobService) -> None:
        """재시도 횟수를 확인하여 재큐잉하거나 FAILED 처리한다.

        retry_count <= max_retries 이면 재큐잉한다.
        예시 (max_retries=3):
          retry_count=1 → 재큐잉 (1번째 재시도)
          retry_count=2 → 재큐잉 (2번째 재시도)
          retry_count=3 → 재큐잉 (3번째 재시도)
          retry_count=4 → FAILED  (재시도 횟수 초과)
        """
        job = service.increment_retry_count(job_id)

        if job.retry_count <= self.max_retries:
            logger.info(
                f"Job {job_id} 재시도 예정 "
                f"({job.retry_count}/{self.max_retries}). 큐에 다시 등록합니다."
            )
            service.update_job(job_id, JobUpdate(status=JobStatus.PENDING))
            self.queue.enqueue(job_id)
        else:
            logger.warning(
                f"Job {job_id} 최대 재시도 횟수 초과 "
                f"({self.max_retries}회). FAILED 처리합니다."
            )
            service.update_job(job_id, JobUpdate(status=JobStatus.FAILED))
