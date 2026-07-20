from fastapi import FastAPI
from fastapi.requests import Request
from fastapi.responses import JSONResponse

from src.db.base import Base
from src.db.session import engine
from src.logging_config import setup_logging

from src.models.user import User  # noqa: F401 (registers model with Base metadata)
from src.models.job import Job  # noqa: F401 (registers model with Base metadata)

from src.routers.user import router as user_router
from src.routers.job import router as job_router

from src.exceptions import AppError

setup_logging()
Base.metadata.create_all(engine)

app = FastAPI()


@app.exception_handler(AppError)
async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


app.include_router(user_router)
app.include_router(job_router)

@app.get("/")
def health():
    return {
        "status": "ok",
        "service": "ai-inference-server"
    }