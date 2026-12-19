from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse

from core.config import PUBLIC_PATHS
from core.security import decode_access_token


async def security_headers_middleware(request: Request, call_next):
    """Add a small set of security headers to every HTTP response."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    return response


async def auth_context_middleware(request: Request, call_next):
    """Populate request.state when a valid Bearer token is present.

    Route level dependencies perform the real authorization checks. This
    middleware only saves the token holder's identity for audit logging and
    for an early rejection of clearly invalid tokens on protected routes.
    """
    path = request.url.path.rstrip("/") or "/"
    request.state.is_public = path in PUBLIC_PATHS or path.startswith("/docs")

    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:].strip()
        if token:
            payload = decode_access_token(token)
            if payload and payload.get("sub"):
                request.state.user_id = int(payload["sub"])
                request.state.user_role = payload.get("role")
            elif not request.state.is_public:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid or expired token"},
                    headers={"WWW-Authenticate": "Bearer"},
                )

    return await call_next(request)


def get_current_user_id(request: Request) -> int:
    """Return the authenticated user id from request state."""
    user_id = getattr(request.state, "user_id", None)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    return int(user_id)


def get_current_user_role(request: Request) -> str:
    """Return the authenticated user role from request state."""
    role = getattr(request.state, "user_role", None)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    return role
