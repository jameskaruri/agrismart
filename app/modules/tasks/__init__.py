"""AgriSmart Tasks Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_organization_id, set_organization_context
from app.modules.tasks.models import Task, TaskActivity, TaskComment, TaskChecklist

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_task(
    farm_id: str,
    title: str,
    description: str = None,
    task_type: str = None,
    priority: str = "medium",
    due_date: str = None,
    estimated_hours: float = None,
    assigned_user_id: str = None,
    db: Session = Depends(get_db)
):
    """Create a new task"""
    from datetime import datetime

    task = Task(
        farm_id=farm_id,
        assigned_user_id=assigned_user_id,
        title=title,
        description=description,
        task_type=task_type,
        priority=priority,
        due_date=datetime.fromisoformat(due_date) if due_date else None,
        estimated_hours=estimated_hours,
        assigned_by="current_user"  # Placeholder
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    return {
        "id": str(task.id),
        "farm_id": task.farm_id,
        "assigned_user_id": task.assigned_user_id,
        "title": task.title,
        "description": task.description,
        "task_type": task.task_type,
        "priority": task.priority,
        "status": task.status,
        "due_date": task.due_date,
        "estimated_hours": task.estimated_hours,
        "created_at": task.created_at
    }


@router.get("/")
def list_tasks(
    farm_id: str = None,
    assigned_user_id: str = None,
    status: str = None,
    db: Session = Depends(get_db)
):
    """List tasks with optional filters"""
    query = db.query(Task)

    if farm_id:
        query = query.filter(Task.farm_id == farm_id)
    if assigned_user_id:
        query = query.filter(Task.assigned_user_id == assigned_user_id)
    if status:
        query = query.filter(Task.status == status)

    tasks = query.all()
    return [
        {
            "id": str(task.id),
            "farm_id": task.farm_id,
            "assigned_user_id": task.assigned_user_id,
            "title": task.title,
            "description": task.description,
            "task_type": task.task_type,
            "priority": task.priority,
            "status": task.status,
            "due_date": task.due_date,
            "estimated_hours": task.estimated_hours,
            "created_at": task.created_at
        }
        for task in tasks
    ]


@router.get("/{task_id}")
def get_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    """Get task by ID"""
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return {
        "id": str(task.id),
        "farm_id": task.farm_id,
        "assigned_user_id": task.assigned_user_id,
        "title": task.title,
        "description": task.description,
        "task_type": task.task_type,
        "priority": task.priority,
        "status": task.status,
        "due_date": task.due_date,
        "estimated_hours": task.estimated_hours,
        "actual_hours": task.actual_hours,
        "created_at": task.created_at,
        "updated_at": task.updated_at
    }


@router.put("/{task_id}")
def update_task(
    task_id: str,
    title: str = None,
    description: str = None,
    task_type: str = None,
    priority: str = None,
    status: str = None,
    due_date: str = None,
    estimated_hours: float = None,
    actual_hours: float = None,
    start_date: str = None,
    completion_date: str = None,
    db: Session = Depends(get_db)
):
    """Update task"""
    from datetime import datetime

    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    if title:
        task.title = title
    if description is not None:
        task.description = description
    if task_type:
        task.task_type = task_type
    if priority:
        task.priority = priority
    if status:
        task.status = status
        if status == "completed" and not task.completion_date:
            task.completion_date = datetime.now()
        elif status == "in_progress" and not task.start_date:
            task.start_date = datetime.now()
    if due_date:
        task.due_date = datetime.fromisoformat(due_date)
    if estimated_hours is not None:
        task.estimated_hours = estimated_hours
    if actual_hours is not None:
        task.actual_hours = actual_hours
    if start_date and not task.start_date:
        task.start_date = datetime.fromisoformat(start_date)

    db.commit()
    db.refresh(task)

    return {
        "id": str(task.id),
        "farm_id": task.farm_id,
        "assigned_user_id": task.assigned_user_id,
        "title": task.title,
        "description": task.description,
        "task_type": task.task_type,
        "priority": task.priority,
        "status": task.status,
        "due_date": task.due_date,
        "estimated_hours": task.estimated_hours,
        "actual_hours": task.actual_hours,
        "created_at": task.created_at,
        "updated_at": task.updated_at
    }


@router.delete("/{task_id}")
def delete_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    """Delete task"""
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully"}