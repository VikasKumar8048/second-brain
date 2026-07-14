# ==========================================================================
# app/services/task_service.py
# --------------------------------------------------------------------------
# Same layered pattern as NoteService/SubjectService.
# ==========================================================================

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.task import Task, TaskStatus
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, db: Session):
        self.db = db
        self.task_repo = TaskRepository(db)

    def create_task(self, owner_id: int, data: TaskCreate) -> Task:
        task = Task(
            title=data.title,
            description=data.description,
            priority=data.priority,
            status=data.status,
            due_date=data.due_date,
            subject_id=data.subject_id,
            owner_id=owner_id,
        )
        return self.task_repo.create(task)

    def list_tasks(
        self, owner_id: int, status: TaskStatus | None, skip: int, limit: int
    ) -> list[Task]:
        return self.task_repo.list_by_owner(owner_id, status, skip, limit)

    def get_task(self, owner_id: int, task_id: int) -> Task:
        return self._get_owned_task_or_404(owner_id, task_id)

    def update_task(self, owner_id: int, task_id: int, data: TaskUpdate) -> Task:
        task = self._get_owned_task_or_404(owner_id, task_id)
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)
        return self.task_repo.update(task)

    def delete_task(self, owner_id: int, task_id: int) -> None:
        task = self._get_owned_task_or_404(owner_id, task_id)
        self.task_repo.soft_delete(task)

    def _get_owned_task_or_404(self, owner_id: int, task_id: int) -> Task:
        task = self.task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task not found.")
        if task.owner_id != owner_id:
            raise ForbiddenException("You don't have access to this task.")
        return task
