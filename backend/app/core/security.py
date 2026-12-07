from fastapi import Request

from starlette.middleware.base import (
    BaseHTTPMiddleware
)

from fastapi.responses import JSONResponse

from app.core.config import settings

class SecurityHeadersMiddleware(BaseHTTPMiddleware):

    async def dispatch(
        self,
        request: Request,
        call_next
    ):

        response = await call_next(request)

        response.headers[
            "X-Content-Type-Options"
        ] = "nosniff"

        response.headers[
            "X-Frame-Options"
        ] = "DENY"

        response.headers[
            "Referrer-Policy"
        ] = "strict-origin-when-cross-origin"

        response.headers[
            "Permissions-Policy"
        ] = (
            "camera=(), "
            "microphone=(), "
            "geolocation=()"
        )

        return response

class RequestSizeMiddleware(BaseHTTPMiddleware):

    async def dispatch(
        self,
        request: Request,
        call_next
    ):

        content_length = request.headers.get(
            "content-length"
        )

        if content_length is not None:

            try:

                size = int(content_length)

                if size < 0:
                    raise ValueError

            except ValueError:

                return JSONResponse(
                    status_code=400,
                    content={
                        "detail": "Invalid Content-Length"
                    }
                )

            if size > settings.max_request_size:

                return JSONResponse(
                    status_code=413,
                    content={
                        "detail": "Request body too large"
                    }
                )

        return await call_next(request)