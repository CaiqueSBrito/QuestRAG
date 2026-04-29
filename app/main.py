from fastapi import FastAPI

from app.api.routes.chat_routes import router as chat_router
from app.api.routes.document_routes import router as document_router
from app.core.settings import settings


app = FastAPI(title=settings.PROJECT_NAME, description=settings.PROJECT_DESCRIPTION, version=settings.PROJECT_VERSION)

app.include_router(document_router)
app.include_router(chat_router)


@app.get("/health", tags=["health"])
def health_check() -> dict:
    return {"status": "ok"}
