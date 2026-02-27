"""Модель проекта."""

import uuid

from task_tracker.interfaces import Displayable, Serializable
from task_tracker.validators import StringLengthValidator
from task_tracker.models.user import User
from task_tracker.models.base import Task  
from task_tracker.models.tasks import Bug, Feature, Epic  


class Project(Serializable, Displayable):
    """Проект, содержащий задачи и участников (композиция).

    Поля:
        id (str): уникальный идентификатор (UUID4)
        name (str): название проекта (3–128 символов)
        tasks (list[Task]): список задач
        members (list[User]): участники проекта

    Магические методы (TODO: реализовать):
        __len__: количество задач
        __contains__: проверка наличия задачи по id (строка)
        __iter__: итерация по задачам
        __getitem__: получение задачи по индексу или срезу
        __str__: название проекта (N задач, M участников)
        __repr__: Project(id='...', name='...')
    """

    name = StringLengthValidator(min_length=3, max_length=128)

    def __init__(self, name: str):
        self.id = str(uuid.uuid4())
        self.name = name
        self.tasks: list = []
        self.members: list = []

    # ── Serializable ────────────────────────────────────────────────

    def to_dict(self) -> dict:
        """Сериализовать задачу в словарь."""
        
        return {
            "id": self.id,
            "name": self.name,
            "members": [m.to_dict() for m in self.members],
            "tasks": [t.to_dict() for t in self.tasks]
        }

    @classmethod
    def from_dict(cls, data: dict):
        project = cls(name=data["name"])
        project.id = data["id"]
        
        for member_data in data.get("members", []):
            project.members.append(User.from_dict(member_data))
        
        for task_data in data.get("tasks", []):
            task_type = task_data["type"]
            
            if task_type == "bug":
                task = Bug.from_dict(task_data)
            elif task_type == "feature":
                task = Feature.from_dict(task_data)
            elif task_type == "epic":
                task = Epic.from_dict(task_data)
            
            assignee_id = task_data.get("assignee_id")
            if assignee_id:
                for member in project.members:
                    if member.id == assignee_id:
                        task.assignee = member
                        break
            
            project.tasks.append(task)
        
        return project

    # ── Displayable ─────────────────────────────────────────────────

    def short_display(self) -> str:
        """Краткое представление для списков."""
        return f"{self.name} (задач: {len(self.tasks)}, участников: {len(self.members)})"

    def full_display(self) -> str:
        """Полное представление с деталями."""
        result = f"""
Проект: {self.name}
ID: {self.id}
Участников: {len(self.members)}
Задач: {len(self.tasks)}

Участники:
"""
        if not self.members:
            result += "  Нет участников\n"
        else:
            for member in self.members:
                result += f"  • {member.short_display()}\n"
        
        result += "Задачи:\n"
        if not self.tasks:
            result += "  Нет задач\n"
        else:
            for task in self.tasks:
                result += f" {task.short_display()}\n"
        
        return result
    
    def add_member(self, user):
        """Добавить участника в проект."""
        if user not in self.members:
            self.members.append(user)
    
     # ── Магические методы (TODO: реализовать) ───────────────────────
    # __len__: len(self.tasks)
    # __contains__: task_id (str) in project → True/False
    # __iter__: iter(self.tasks)
    # __getitem__: self.tasks[index] или self.tasks[slice]

    def __len__(self) -> int:
        """Количество задач в проекте."""
        return len(self.tasks)

    def __contains__(self, item) -> bool:
        """Проверка наличия задачи по ID."""
        if isinstance(item, str):
            return any(task.id == item for task in self.tasks)
        elif isinstance(item, Task):
            return any(task.id == item.id for task in self.tasks)
        return False

    def __iter__(self):
        """Итерация по задачам проекта."""
        return iter(self.tasks)

    def __getitem__(self, key):
        """Получение задачи по индексу или срезу."""
        return self.tasks[key]

    def __str__(self) -> str:
        """Название проекта (N задач, M участников)."""
        return f"{self.name} ({len(self.tasks)} задач, {len(self.members)} участников)"

    def __repr__(self) -> str:
        """Отладочное представление: Project(id='...', name='...')"""
        return f"Project(id='{self.id}', name='{self.name}')"
