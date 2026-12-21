"""ASGI guard that bounds upload request bodies before Starlette buffers them.

Starlette parses (and spools to disk) the whole multipart body before the endpoint runs,
so the endpoint alone cannot stop an oversized upload early. This applies only to the
document upload route and allows a fixed allowance for multipart framing on top of
DOCUMENT_MAX_SIZE_MB; the exact file-size check still happens in the storage service.
"""
import json
import re

from app.core.config import settings

MULTIPART_OVERHEAD_BYTES = 1024 * 1024
_UPLOAD_PATH = re.compile(r"^/api/v1/projects/\d+/documents/?$")


class UploadSizeLimitMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST" or not _UPLOAD_PATH.match(scope["path"]):
            await self.app(scope, receive, send)
            return

        limit = settings.document_max_size_bytes + MULTIPART_OVERHEAD_BYTES
        declared = dict(scope["headers"]).get(b"content-length")
        if declared is not None and declared.isdigit() and int(declared) > limit:
            await self._reject(send)
            return

        received = 0
        rejected = False

        async def limited_receive():
            nonlocal received, rejected
            if rejected:
                return {"type": "http.disconnect"}
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > limit:
                    rejected = True
                    await self._reject(send)
                    return {"type": "http.disconnect"}
            return message

        async def guarded_send(message):
            if not rejected:
                await send(message)

        await self.app(scope, limited_receive, guarded_send)

    @staticmethod
    async def _reject(send):
        body = json.dumps(
            {
                "success": False,
                "error": f"File exceeds the maximum allowed size of {settings.DOCUMENT_MAX_SIZE_MB} MB.",
                "error_code": "PAYLOAD_TOO_LARGE",
            }
        ).encode()
        await send(
            {
                "type": "http.response.start",
                "status": 413,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode()),
                    (b"connection", b"close"),
                ],
            }
        )
        await send({"type": "http.response.body", "body": body})
