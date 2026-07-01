# Defines the queue interface for Job processing.
from typing import Protocol


class JobQueue(Protocol):
    def enqueue(self, job_id: int) -> None:
        """Job ID를 큐에 추가한다."""
        ...

    def dequeue(self, timeout: int) -> int | None:
        """큐에서 Job ID를 꺼낸다. timeout 초 동안 대기하며 없으면 None을 반환한다."""
        ...
