# Redis List를 사용한 JobQueue 구현. RPUSH로 추가, Worker는 BLPOP으로 꺼냄 (FIFO).
import os

import redis
from dotenv import load_dotenv

load_dotenv()

# Worker의 BLPOP 대기 시간. socket_timeout은 반드시 이 값보다 커야 한다.
# 같거나 작으면 Redis가 nil을 보내기 전에 소켓이 먼저 끊겨 불필요한 TimeoutError가 발생한다.
DEQUEUE_TIMEOUT_SECONDS = 5

# socket_timeout: Python 소켓이 Redis 응답을 기다리는 최대 시간.
# BLPOP은 DEQUEUE_TIMEOUT_SECONDS 내에 반드시 응답(nil 또는 값)을 보내므로,
# 그보다 여유 있게 설정해야 정상 응답을 TimeoutError로 오인하지 않는다.
# 이 값이 초과될 때는 실제 연결 장애 상황이며, redis-py ConnectionPool이 다음 호출 시 재연결한다.
_SOCKET_TIMEOUT_SECONDS = DEQUEUE_TIMEOUT_SECONDS + 2

QUEUE_KEY = "job_queue"

# 모듈 레벨 단일 클라이언트. redis.Redis()는 내부적으로 ConnectionPool을 관리한다.
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True,
    socket_timeout=_SOCKET_TIMEOUT_SECONDS,
    socket_connect_timeout=3,
)


class RedisJobQueue:
    def __init__(self, client: redis.Redis) -> None:
        self.client = client

    def enqueue(self, job_id: int) -> None:
        """Job ID를 큐의 오른쪽에 추가한다. Worker는 왼쪽에서 꺼내므로 FIFO가 보장된다."""
        self.client.rpush(QUEUE_KEY, job_id)

    def dequeue(self, timeout: int = DEQUEUE_TIMEOUT_SECONDS) -> int | None:
        """큐의 왼쪽에서 Job ID를 꺼낸다. timeout 초 동안 대기하며 없으면 None을 반환한다.

        BLPOP은 (key, value) 튜플을 반환하거나, timeout 초 후 None을 반환한다.
        decode_responses=True 설정으로 value는 이미 str 타입이다.
        연결 장애 시 redis.exceptions.TimeoutError가 발생하며, 호출자가 처리해야 한다.
        """
        result = self.client.blpop(QUEUE_KEY, timeout=timeout)
        if result is None:
            return None
        _, job_id_str = result
        return int(job_id_str)
