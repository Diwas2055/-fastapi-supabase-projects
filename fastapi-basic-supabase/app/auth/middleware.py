from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import time
from loguru import logger
from typing import Callable

from app.auth.supabase_auth import supabase_auth


class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware for JWT token validation and request logging."""

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()

        # Skip auth for public endpoints
        public_paths = [
            "/docs",
            "/redoc",
            "/openapi.json",
            "/health",
            "/auth/login",
            "/auth/register",
            "/auth/magic-link",
            "/webhooks",
        ]

        if any(request.url.path.startswith(path) for path in public_paths):
            response = await call_next(request)
            process_time = time.time() - start_time
            response.headers["X-Process-Time"] = str(process_time)
            return response

        # Extract token from Authorization header
        authorization = request.headers.get("Authorization")
        if authorization and authorization.startswith("Bearer "):
            token = authorization.split(" ")[1]

            # Verify token
            payload = await supabase_auth.verify_supabase_token(token)
            if payload:
                # Add user info to request state
                request.state.user_id = payload.get("sub")
                request.state.user_email = payload.get("email")
                request.state.user_role = payload.get("user_metadata", {}).get(
                    "role", "user"
                )
            else:
                # Invalid token
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Invalid authentication credentials"},
                )

        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            logger.error(f"Request processing error: {e}")
            return JSONResponse(
                status_code=500, content={"detail": "Internal server error"}
            )

        # Add processing time header
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)

        # Log request
        logger.info(
            f"{request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Time: {process_time:.4f}s"
        )

        return response
