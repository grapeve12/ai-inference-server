# Defines allowed Job status transitions and validates them.
from src.models.job import JobStatus
from src.exceptions import InvalidStateTransitionError

# 각 상태에서 전환 가능한 상태 목록.
# Worker/Executor 통합 기준:
#   PENDING -> RUNNING   : Worker가 Job을 가져갈 때
#   RUNNING -> PENDING   : Executor가 실패 후 재시도를 위해 큐에 다시 등록할 때
#   RUNNING -> COMPLETED : Executor가 성공적으로 완료할 때
#   RUNNING -> FAILED    : Executor가 최대 재시도 횟수 초과 후 종료할 때
#   PENDING/RUNNING -> CANCELLED : 사용자가 취소할 때
# COMPLETED, FAILED, CANCELLED 는 종료 상태이므로 추가 전환 없음.
ALLOWED_TRANSITIONS: dict[JobStatus, set[JobStatus]] = {
    JobStatus.PENDING: {JobStatus.RUNNING, JobStatus.CANCELLED},
    JobStatus.RUNNING: {JobStatus.PENDING, JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED},
    JobStatus.COMPLETED: set(),
    JobStatus.FAILED: set(),
    JobStatus.CANCELLED: set(),
}


def validate_transition(current: JobStatus, next_status: JobStatus) -> None:
    """현재 상태에서 next_status로의 전환이 유효한지 검증한다.

    유효하지 않으면 InvalidStateTransitionError를 발생시킨다.
    """
    allowed = ALLOWED_TRANSITIONS.get(current, set())
    if next_status not in allowed:
        allowed_values = [s.value for s in allowed]
        raise InvalidStateTransitionError(
            f"'{current.value}' 상태에서 '{next_status.value}'로 전환할 수 없습니다. "
            f"허용된 전환: {allowed_values}"
        )
