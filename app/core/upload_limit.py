from fastapi import HTTPException, status

from app.core.settings import settings

MULTIPART_OVERHEAD = 64 * 1024


class UploadLimitMiddleware:
    """Stop reading an oversized body before the multipart parser spools it to disk."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"].rstrip("/") != "/documents/ingest":
            return await self.app(scope, receive, send)
        received = 0

        async def limited():
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > settings.MAX_UPLOAD_BYTES + MULTIPART_OVERHEAD:
                raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "PDF exceeds the upload limit")
            return message

        await self.app(scope, limited, send)
