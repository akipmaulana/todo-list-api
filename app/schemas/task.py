from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from app.models.task import PriorityEnum, StatusEnum

_TASK_EXAMPLE = {
    "title": "Finish project report",
    "description": "Complete the Q2 report and share with the team",
    "priority": "High",
    "status": "In Progress",
    "category": "Work",
    "due_date": "2026-05-10T17:00:00Z",
}


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: PriorityEnum = PriorityEnum.medium
    status: StatusEnum = StatusEnum.pending
    category: Optional[str] = None
    due_date: Optional[datetime] = None

    model_config = {"json_schema_extra": {"examples": [_TASK_EXAMPLE]}}

    @field_validator("title")
    @classmethod
    def title_max_length(cls, v: str) -> str:
        if len(v) > 200:
            raise ValueError("Title must be at most 200 characters")
        return v.strip()

    @field_validator("description")
    @classmethod
    def description_max_length(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > 1000:
            raise ValueError("Description must be at most 1000 characters")
        return v


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[PriorityEnum] = None
    status: Optional[StatusEnum] = None
    category: Optional[str] = None
    due_date: Optional[datetime] = None

    model_config = {
        "json_schema_extra": {
            "examples": [{"status": "Completed", "priority": "Low"}]
        }
    }

    @field_validator("title")
    @classmethod
    def title_max_length(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            if len(v) > 200:
                raise ValueError("Title must be at most 200 characters")
            return v.strip()
        return v

    @field_validator("description")
    @classmethod
    def description_max_length(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > 1000:
            raise ValueError("Description must be at most 1000 characters")
        return v


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: PriorityEnum
    status: StatusEnum
    category: Optional[str]
    due_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    **_TASK_EXAMPLE,
                    "created_at": "2026-05-01T10:00:00Z",
                    "updated_at": "2026-05-01T10:00:00Z",
                }
            ]
        },
    }


class TaskListResponse(BaseModel):
    tasks: list[TaskResponse]
    total: int
    page: int
    limit: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "tasks": [
                        {
                            "id": 1,
                            **_TASK_EXAMPLE,
                            "created_at": "2026-05-01T10:00:00Z",
                            "updated_at": "2026-05-01T10:00:00Z",
                        }
                    ],
                    "total": 1,
                    "page": 1,
                    "limit": 10,
                }
            ]
        }
    }

