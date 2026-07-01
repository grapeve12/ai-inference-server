# Publishes job status change events to Redis Pub/Sub channels.
import json

import redis

from src.models.job import JobStatus

JOB_CHANNEL_PREFIX = "job"


class JobEventPublisher:
    def __init__(self, client: redis.Redis) -> None:
        self.client = client

    def publish(self, job_id: int, status: JobStatus) -> None:
        """job:{job_id} 채널에 상태 변경 이벤트를 발행한다."""
        channel = f"{JOB_CHANNEL_PREFIX}:{job_id}"
        message = json.dumps({"job_id": job_id, "status": status.value})
        self.client.publish(channel, message)
