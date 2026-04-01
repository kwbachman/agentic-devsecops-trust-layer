"""
Task management routes.

In-memory store — no database. This keeps the sample app self-contained
so the pipeline demo doesn't depend on external infrastructure.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter()

# In-memory task store: {task_id: Task}
_tasks: dict[int, "Task"] = {}
_next_id: int = 1


class Task(BaseModel):
    id: int
    title: str
    done: bool = False


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


class TaskUpdate(BaseModel):
    done: bool


@router.get("/", response_model=list[Task])
def list_tasks() -> list[Task]:
    """Return all tasks."""
    return list(_tasks.values())


@router.post("/", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(body: TaskCreate) -> Task:
    """Create a new task."""
    global _next_id
    task = Task(id=_next_id, title=body.title)
    _tasks[_next_id] = task
    _next_id += 1
    return task


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    """Retrieve a single task by ID."""
    task = _tasks.get(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=Task)
def update_task(task_id: int, body: TaskUpdate) -> Task:
    """Mark a task done or not done."""
    task = _tasks.get(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task.done = body.done
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    """Delete a task."""
    if task_id not in _tasks:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    del _tasks[task_id]
