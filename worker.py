# Standalone Worker process. Consumes jobs from Redis Queue and delegates execution to JobExecutor.
import logging
import signal

import redis
from sqlalchemy.orm import Session

from src.db.session import SessionLocal
from src.executor import JobExecutor
from src.logging_config import setup_logging
from src.pubsub.job_event_publisher import JobEventPublisher
from src.queue.redis_queue import DEQUEUE_TIMEOUT_SECONDS, RedisJobQueue, redis_client
from src.repositories.job import JobRepository
from src.repositories.user import UserRepository
from src.services.job import JobService

setup_logging()
logger = logging.getLogger(__name__)

_running = True


def _handle_signal(signum: int, frame: object) -> None:
    global _running
    logger.info("종료 신호 수신. 현재 Job 처리 완료 후 종료합니다.")
    _running = False


def _make_service(queue: RedisJobQueue, publisher: JobEventPublisher) -> tuple[JobService, Session]:
    """Job마다 독립된 DB Session과 JobService를 생성한다."""
    db = SessionLocal()
    service = JobService(JobRepository(db), UserRepository(db), queue, publisher)
    return service, db


def run() -> None:
    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    queue = RedisJobQueue(redis_client)
    publisher = JobEventPublisher(redis_client)
    executor = JobExecutor(queue)
    logger.info("Worker 시작. Redis 큐 대기 중...")

    try:
        while _running:
            try:
                job_id = queue.dequeue(timeout=DEQUEUE_TIMEOUT_SECONDS)
            except redis.exceptions.TimeoutError:
                logger.warning("Redis 연결 장애 감지. ConnectionPool이 다음 시도 시 재연결합니다.")
                continue

            if job_id is None:
                continue

            # _make_service 실패 시 db가 미정의 상태에서 finally가 실행되는 것을 방지한다.
            db: Session | None = None
            try:
                service, db = _make_service(queue, publisher)
                executor.execute(job_id, service)
            except Exception as e:
                logger.error(f"Job {job_id} 처리 중 예상치 못한 오류: {e}", exc_info=True)
            finally:
                if db is not None:
                    db.close()

    finally:
        redis_client.close()
        logger.info("Redis 연결 종료. Worker 종료.")


if __name__ == "__main__":
    run()
