from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi

from app.api.routes import auth, tasks
from app.config import settings

_DESCRIPTION = """
## To-Do List API

A production-ready REST API for managing personal to-do items.

### Getting started

1. **Register** a new account via `POST /auth/register`.
2. **Login** via `POST /auth/login` to receive a JWT token.
3. Click the **Authorize** button (🔒) at the top of this page, paste the token, and click *Authorize*.
4. All `/tasks` endpoints are now unlocked for testing.

### Features

- Full CRUD on tasks with pagination, filtering, and full-text search
- Priority levels: `Low` · `Medium` · `High` · `Urgent`
- Status tracking: `Pending` → `In Progress` → `Completed`
- Per-user data isolation — users only see their own tasks
- JWT Bearer authentication (1-hour expiry)
"""

_TAGS_METADATA = [
    {
        "name": "Authentication",
        "description": "Register a new account and obtain a JWT token for subsequent requests.",
    },
    {
        "name": "Tasks",
        "description": (
            "Create, read, update, and delete tasks. "
            "All endpoints require a valid Bearer token in the `Authorization` header."
        ),
    },
    {
        "name": "Health",
        "description": "Service liveness probe.",
    },
]

app = FastAPI(
    title="To-Do List API",
    description=_DESCRIPTION,
    version="1.0.0",
    openapi_tags=_TAGS_METADATA,
    docs_url="/docs",
    redoc_url="/redoc",
    swagger_ui_parameters={
        "persistAuthorization": True,
        "displayRequestDuration": True,
        "filter": True,
        "tryItOutEnabled": True,
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "status_code": 500,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


app.include_router(auth.router)
app.include_router(tasks.router)


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}

