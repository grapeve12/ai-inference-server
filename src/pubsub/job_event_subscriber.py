# Subscribes to job status change events via Redis Pub/Sub. Each call creates a dedicated async connection.
import json
import os
from typing import AsyncGenerator

import redis.asyncio as aioredis
from dotenv import load_dotenv
from starlette.requests import Request

load_dotenv()

JOB_CHANNEL_PREFIX = "job"

# 메시지가 없을 때 하트비트를 보내는 간격(초).
# 대부분의 프록시/로드밸런서는 60초 이상 유휴 연결을 끊으므로 여유 있게 설정한다.
HEARTBEAT_INTERVAL_SECONDS = 15


async def subscribe_job_events(
    job_id: int,
    request: Request,
) -> AsyncGenerator[dict | None, None]:
    """job:{job_id} 채널을 구독하고 이벤트를 yield한다.

    실제 이벤트는 dict를 yield하고, 하트비트 신호는 None을 yield한다.
    클라이언트 연결 해제 감지 시 루프를 종료하며, finally에서 연결을 반드시 정리한다.
    """
    client = aioredis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        decode_responses=True,
    )
    pubsub = client.pubsub()
    try:
        await pubsub.subscribe(f"{JOB_CHANNEL_PREFIX}:{job_id}")
        while not await request.is_disconnected():
            message = await pubsub.get_message(
                ignore_subscribe_messages=True,
                timeout=HEARTBEAT_INTERVAL_SECONDS,
            )
            if message is None:
                yield None  # 하트비트 신호: 메시지 없이 timeout 경과
            else:
                yield json.loads(message["data"])
    finally:
        # pubsub.aclose()가 실패해도 client.aclose()가 반드시 실행되도록 중첩한다.
        try:
            await pubsub.aclose()
        finally:
            await client.aclose()
