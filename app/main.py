from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.chat_routes import router as chat_router
from app.api.routes.document_routes import router as document_router
from app.core.settings import settings
from app.core.upload_limit import UploadLimitMiddleware
from app.services.job_service import JobService


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.jobs = JobService(settings.JOB_DB_PATH, settings.INGEST_QUEUE_SIZE)
    yield
    app.state.jobs.close()


app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.PROJECT_VERSION,
    lifespan=lifespan,
)

app.add_middleware(UploadLimitMiddleware)
app.include_router(document_router)
app.include_router(chat_router)


@app.get("/health", tags=["health"])
def health_check() -> dict:
    return {"status": "ok"}
