from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.task import PriorityEnum, StatusEnum, Task
from app.models.user import User
from app.schemas.task import TaskCreate, TaskListResponse, TaskResponse, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["Tasks"])

_AUTH_ERRORS = {
    401: {"description": "Missing or invalid Bearer token"},
}
_NOT_FOUND = {404: {"description": "Task not found"}}


@router.get(
    "",
    response_model=TaskListResponse,
    responses=_AUTH_ERRORS,
    summary="List tasks",
    description=(
        "Return a paginated list of the authenticated user's tasks. "
        "Supports filtering by `status`, `priority`, and `category`, "
        "plus full-text `search` across title and description."
    ),
)
def list_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page (max 100)"),
    status_filter: Optional[StatusEnum] = Query(None, alias="status", description="Filter by status"),
    priority: Optional[PriorityEnum] = Query(None, description="Filter by priority"),
    category: Optional[str] = Query(None, description="Filter by category name"),
    search: Optional[str] = Query(None, description="Full-text search in title and description"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskListResponse:
    query = db.query(Task).filter(Task.user_id == current_user.id)

    if status_filter:
        query = query.filter(Task.status == status_filter)
    if priority:
        query = query.filter(Task.priority == priority)
    if category:
        query = query.filter(Task.category == category)
    if search:
        term = f"%{search}%"
        query = query.filter(
            or_(Task.title.ilike(term), Task.description.ilike(term))
        )

    total = query.with_entities(func.count()).scalar()
    tasks = query.offset((page - 1) * limit).limit(limit).all()

    return TaskListResponse(tasks=tasks, total=total, page=page, limit=limit)


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    responses={**_AUTH_ERRORS, **_NOT_FOUND},
    summary="Get a task",
    description="Retrieve a single task by its ID. Only the owning user can access it.",
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    responses={**_AUTH_ERRORS, 422: {"description": "Validation error"}},
    summary="Create a task",
    description="Create a new task for the authenticated user.",
)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    task = Task(user_id=current_user.id, **payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    responses={**_AUTH_ERRORS, **_NOT_FOUND, 422: {"description": "Validation error"}},
    summary="Update a task",
    description=(
        "Partially update a task. Only fields included in the request body are changed. "
        "Omit any field you do not want to modify."
    ),
)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={**_AUTH_ERRORS, **_NOT_FOUND},
    summary="Delete a task",
    description="Permanently delete a task. Returns `204 No Content` on success.",
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    db.delete(task)
    db.commit()

