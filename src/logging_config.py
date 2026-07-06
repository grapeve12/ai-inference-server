# Application-wide logging configuration shared by the API server and Worker.
import logging


def setup_logging() -> None:
    """로깅 설정을 초기화한다. API 서버(main.py)와 Worker(worker.py) 모두 이 함수를 호출한다.

    force=True: uvicorn이 루트 핸들러를 먼저 설정한 경우에도 덮어쓴다.
    uvicorn 자체 로거(uvicorn.access 등)는 propagate=False이므로 영향을 받지 않는다.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        force=True,
    )

    # SQLAlchemy SQL 쿼리 로그를 억제한다.
    # 쿼리를 확인하려면 이 레벨을 DEBUG로 변경한다.
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
