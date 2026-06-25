from fastapi import FastAPI

from src.db.base import Base
from src.db.session import engine

from src.models.user import User
from src.models.job import Job

# api 등록
from src.api.user import router as user_router
from src.api.job import router as job_router

Base.metadata.create_all(engine)

app = FastAPI()

app.include_router(user_router)
app.include_router(job_router)